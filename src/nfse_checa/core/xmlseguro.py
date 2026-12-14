"""Leitura segura de XML de NFS-e/DPS — a entrada é hostil até prova em contrário.

XML fiscal chega de terceiros (emissor, ERP, cliente do contador) e é o
vetor clássico de XXE e de "billion laughs" (expansão exponencial de
entidades). A defesa aqui é em camadas, e nenhuma camada confia na outra:

1. Teto de bytes por documento, antes de qualquer parsing.
2. Varredura prévia recusando DTD e entidades (``<!DOCTYPE``, ``<!ENTITY``,
   ``<!ELEMENT``, ``<!ATTLIST``, ``<!NOTATION``), instruções de
   processamento que não sejam a declaração XML e ``xml-stylesheet``.
3. Parser ``defusedxml`` com ``forbid_dtd``, ``forbid_entities`` e
   ``forbid_external`` — mesmo que a varredura falhasse, o parser recusa.
4. Tetos estruturais pós-parse: número de elementos, profundidade, tamanho
   de texto e de atributos, e recusa de XInclude.

Nenhum arquivo, rede ou entidade externa é acessado durante a leitura.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET  # noqa: S405 - só tipos; o parse é do defusedxml

from defusedxml.common import DefusedXmlException
from defusedxml.ElementTree import fromstring as _parse_defused

MAX_XML_BYTES = 262_144  # 256 KiB por nota — NFS-e real fica bem abaixo disso
MAX_ELEMENTOS = 10_000
MAX_PROFUNDIDADE = 64
MAX_TEXTO = 20_000
MAX_ATRIBUTOS = 64
MAX_ATRIBUTO = 2_000

_PROIBIDOS = (
    b"<!doctype",
    b"<!entity",
    b"<!element",
    b"<!attlist",
    b"<!notation",
    b"xml-stylesheet",
)
# Instrução de processamento que não é a declaração <?xml ...?>.
_PI_ESTRANHA = re.compile(rb"<\?(?!xml[\s?])", re.IGNORECASE)
_XINCLUDE = "{http://www.w3.org/2001/XInclude}include"


class XmlInvalido(ValueError):
    """XML recusado, com código estável para a API e para os testes."""

    def __init__(self, codigo: str, mensagem: str) -> None:
        super().__init__(mensagem)
        self.codigo = codigo
        self.mensagem = mensagem


def _como_bytes(dados: bytes | str) -> bytes:
    if isinstance(dados, str):
        return dados.encode("utf-8", errors="strict")
    return bytes(dados)


def parse_xml_seguro(dados: bytes | str, *, max_bytes: int = MAX_XML_BYTES) -> ET.Element:
    """Parseia um XML recusando DTD/entidades/XXE e estruturas abusivas."""
    bruto = _como_bytes(dados)
    if not bruto.strip():
        raise XmlInvalido("xml_vazio", "XML vazio: nenhum documento foi enviado.")
    if len(bruto) > max_bytes:
        raise XmlInvalido(
            "xml_grande_demais",
            f"XML com {len(bruto)} bytes passa do teto de {max_bytes} bytes por nota.",
        )
    if b"\x00" in bruto:
        raise XmlInvalido("xml_invalido", "XML contém byte nulo e foi recusado.")
    minusculo = bruto.lower()
    for marcador in _PROIBIDOS:
        if marcador in minusculo:
            raise XmlInvalido(
                "xml_com_dtd_ou_entidade",
                "XML com DTD/entidade foi recusado (proteção anti-XXE e "
                "anti-expansão de entidades). NFS-e/DPS não precisa de DTD.",
            )
    if _PI_ESTRANHA.search(bruto):
        raise XmlInvalido(
            "xml_com_instrucao_estranha",
            "XML com instrução de processamento estranha foi recusado.",
        )
    try:
        raiz = _parse_defused(bruto, forbid_dtd=True, forbid_entities=True, forbid_external=True)
    except DefusedXmlException as exc:
        raise XmlInvalido(
            "xml_com_dtd_ou_entidade",
            "XML recusado pelo parser seguro (DTD/entidade externa).",
        ) from exc
    except ET.ParseError as exc:
        raise XmlInvalido(
            "xml_malformado",
            "XML malformado: não foi possível ler o documento. Confira se o "
            "arquivo não está truncado e se é um XML de NFS-e/DPS.",
        ) from exc
    _conferir_estrutura(raiz)
    return raiz


def _conferir_estrutura(raiz: ET.Element) -> None:
    total = 0
    pilha: list[tuple[ET.Element, int]] = [(raiz, 1)]
    while pilha:
        elemento, profundidade = pilha.pop()
        total += 1
        if total > MAX_ELEMENTOS:
            raise XmlInvalido(
                "xml_complexo_demais",
                f"XML com mais de {MAX_ELEMENTOS} elementos foi recusado.",
            )
        if profundidade > MAX_PROFUNDIDADE:
            raise XmlInvalido(
                "xml_complexo_demais",
                f"XML aninhado além de {MAX_PROFUNDIDADE} níveis foi recusado.",
            )
        if elemento.tag == _XINCLUDE:
            raise XmlInvalido(
                "xml_com_xinclude", "XML com XInclude foi recusado (inclusão externa)."
            )
        if len(elemento.attrib) > MAX_ATRIBUTOS:
            raise XmlInvalido(
                "xml_complexo_demais", "XML com atributos demais num elemento foi recusado."
            )
        for valor in elemento.attrib.values():
            if len(valor) > MAX_ATRIBUTO:
                raise XmlInvalido(
                    "xml_complexo_demais", "XML com atributo longo demais foi recusado."
                )
        if elemento.text and len(elemento.text) > MAX_TEXTO:
            raise XmlInvalido(
                "xml_complexo_demais", "XML com texto longo demais num campo foi recusado."
            )
        for filho in elemento:
            pilha.append((filho, profundidade + 1))


def nome_local(tag: str) -> str:
    """Nome da tag sem namespace: ``{ns}infDPS`` -> ``infDPS``."""
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def todos(raiz: ET.Element, *nomes: str) -> list[ET.Element]:
    """Todos os elementos com um dos nomes locais, em qualquer posição."""
    alvo = set(nomes)
    return [el for el in raiz.iter() if nome_local(el.tag) in alvo]


def primeiro(raiz: ET.Element, *nomes: str) -> ET.Element | None:
    achados = todos(raiz, *nomes)
    return achados[0] if achados else None


def texto_de(raiz: ET.Element, *nomes: str) -> str | None:
    elemento = primeiro(raiz, *nomes)
    if elemento is None or elemento.text is None:
        return None
    texto = elemento.text.strip()
    return texto or None


def tem(raiz: ET.Element, *nomes: str) -> bool:
    return primeiro(raiz, *nomes) is not None
