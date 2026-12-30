"""Motor de conferência: uma nota, um veredito; um lote, um resumo.

A leitura é tolerante à posição e ao namespace dos campos (emissores
organizam o XML de jeitos diferentes) e intolerante a XML hostil
(ver ``xmlseguro``). Cada achado diz a regra, a severidade, o campo, o que
corrigir e a fonte com data — o contador não precisa adivinhar o porquê.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET  # noqa: S405 - só tipos
from collections import Counter
from collections.abc import Sequence
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from .regras import CST_SEM_GRUPO, DATA_REGRAS, OP_SIMP_OPTANTE, regra
from .xmlseguro import XmlInvalido, nome_local, parse_xml_seguro, primeiro, tem, texto_de

MAX_NOTAS_LOTE = 100
_DATA_ADEQUACAO = date(2027, 1, 1)
_RE_CODIGO_6 = re.compile(r"^\d{6}$")
_RE_CST = re.compile(r"^\d{3}$")
_RE_CHAVE = re.compile(r"^[A-Za-z0-9]{20,80}$")


def _achado(regra_id: str, severidade: str, campo: str, mensagem: str, corrigir: str) -> dict:
    base = regra(regra_id)
    return {
        "regra": regra_id,
        "titulo": base["titulo"],
        "severidade": severidade,
        "campo": campo,
        "mensagem": mensagem,
        "corrigir": corrigir,
        "fonte": base["fonte"],
        "data_regra": DATA_REGRAS,
    }


def _so_digitos(texto: str | None) -> str:
    return re.sub(r"\D", "", texto or "")


def cnpj_valido(cnpj: str) -> bool:
    digitos = _so_digitos(cnpj)
    if len(digitos) != 14 or len(set(digitos)) == 1:
        return False
    for tamanho in (12, 13):
        soma = 0
        peso = tamanho - 7
        for i in range(tamanho):
            soma += int(digitos[i]) * peso
            peso = peso - 1 if peso > 2 else 9
        resto = soma % 11
        esperado = 0 if resto < 2 else 11 - resto
        if int(digitos[tamanho]) != esperado:
            return False
    return True


def cpf_valido(cpf: str) -> bool:
    digitos = _so_digitos(cpf)
    if len(digitos) != 11 or len(set(digitos)) == 1:
        return False
    for tamanho in (9, 10):
        soma = sum(int(digitos[i]) * (tamanho + 1 - i) for i in range(tamanho))
        esperado = (soma * 10) % 11 % 10
        if int(digitos[tamanho]) != esperado:
            return False
    return True


def _decimal(texto: str | None) -> Decimal | None:
    if texto is None:
        return None
    limpo = texto.strip().replace(".", "").replace(",", ".") if "," in texto else texto.strip()
    try:
        return Decimal(limpo)
    except InvalidOperation:
        return None


def _data(texto: str | None) -> date | None:
    if not texto:
        return None
    limpo = texto.strip()
    try:
        return date.fromisoformat(limpo[:10])
    except ValueError:
        pass  # nao era data ISO curta: tenta o formato completo logo abaixo
    try:
        return datetime.fromisoformat(limpo.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def _documento_de(raiz: ET.Element, grupo: str) -> str | None:
    """CNPJ/CPF dentro de prest/toma (sem confundir um com o outro)."""
    bloco = primeiro(raiz, grupo)
    if bloco is None:
        return None
    for nome in ("CNPJ", "CPF"):
        valor = texto_de(bloco, nome)
        if valor:
            return valor
    return None


def extrair(raiz: ET.Element) -> dict:
    """Campos que a conferência enxerga, sem depender de namespace."""
    inf = primeiro(raiz, "infNFSe", "infDPS")
    versao = raiz.attrib.get("versao") or (inf.attrib.get("versao") if inf is not None else None)
    chave = None
    if inf is not None:
        chave = inf.attrib.get("Id") or inf.attrib.get("id")
    chave = chave or texto_de(raiz, "chNFSe", "chave")
    tem_grupo = tem(raiz, "gIBSCBS")
    cst = texto_de(raiz, "CST")
    cclass = texto_de(raiz, "cClassTrib")
    if versao in ("1.01", "1.02"):
        leiaute, leiaute_origem = versao, "declarado no XML (atributo versao)"
    elif tem_grupo or cst or cclass:
        leiaute, leiaute_origem = "1.02", "inferido pela presença de campos de IBS/CBS"
    else:
        leiaute, leiaute_origem = "1.01 ou anterior", "inferido pela ausência de IBS/CBS"
    return {
        "tipo_documento": (
            "NFSe" if tem(raiz, "infNFSe") else "DPS" if tem(raiz, "infDPS") else "desconhecido"
        ),
        "leiaute": leiaute,
        "leiaute_origem": leiaute_origem,
        "chave": chave,
        "numero": texto_de(raiz, "nNFSe", "nDPS"),
        "serie": texto_de(raiz, "serie"),
        "data_emissao": texto_de(raiz, "dhEmi", "dhProc"),
        "data_competencia": texto_de(raiz, "dCompet"),
        "municipio_codigo": texto_de(raiz, "cLocEmi", "cMun", "codigoMunicipio"),
        "prestador_documento": _documento_de(raiz, "prest"),
        "tomador_documento": _documento_de(raiz, "toma"),
        "op_simp_nac": texto_de(raiz, "opSimpNac"),
        "reg_ap_ibs_cbs_sn": texto_de(raiz, "regApIBSCBSSN"),
        "c_atv_sn": texto_de(raiz, "cAtvSN"),
        "c_trib_nac": texto_de(raiz, "cTribNac"),
        "valor_servico": texto_de(raiz, "vServ", "vLiq"),
        "cst": cst,
        "c_class_trib": cclass,
        "c_ind_op": texto_de(raiz, "cIndOp"),
        "tem_grupo_ibs_cbs": tem_grupo,
        "v_ibs": texto_de(raiz, "vIBS"),
        "v_cbs": texto_de(raiz, "vCBS"),
        "ver_calc_ibs_cbs": texto_de(raiz, "verCalcIBSCBS"),
        "tem_locacao": tem(raiz, "gLocacao", "locacao", "imovel", "gImovel"),
        "tem_condominio": tem(raiz, "gCondominio", "condominio", "gDesconto"),
    }


def _conferir_campos(raiz: ET.Element, campos: dict, referencia: date) -> list[dict]:
    achados: list[dict] = []
    cst = campos["cst"]
    dispensa_grupo = cst in CST_SEM_GRUPO
    tem_ibs_cbs = bool(campos["tem_grupo_ibs_cbs"] or cst or campos["c_class_trib"])

    if campos["tipo_documento"] == "desconhecido":
        achados.append(
            _achado(
                "NFSE017",
                "erro",
                "infNFSe/infDPS",
                "O XML não traz infNFSe nem infDPS.",
                "Confira se o arquivo é mesmo uma NFS-e/DPS do padrão nacional.",
            )
        )
    if campos["leiaute"].startswith("1.01"):
        achados.append(
            _achado(
                "NFSE018",
                "alerta",
                "versao",
                f"Leiaute {campos['leiaute']} ({campos['leiaute_origem']}).",
                "Adequar o emissor ao leiaute 1.02 da NT 009 até 01/01/2027.",
            )
        )

    # --- IBS/CBS -------------------------------------------------------
    if not tem_ibs_cbs:
        severidade = "erro" if referencia >= _DATA_ADEQUACAO else "alerta"
        achados.append(
            _achado(
                "NFSE001",
                severidade,
                "gIBSCBS/CST/cClassTrib",
                "Nota sem nenhum campo de IBS/CBS: já é desconformidade "
                "(sem recusa até 31/12/2026) e passa a barrar a emissão "
                "na adequação de 01/01/2027.",
                "Emitir no leiaute 1.02 com CST, cClassTrib, cIndOp e o "
                "grupo gIBSCBS (quando o CST exigir).",
            )
        )
    else:
        if not cst:
            achados.append(
                _achado(
                    "NFSE002",
                    "erro",
                    "CST",
                    "Falta o CST do IBS/CBS.",
                    "Informar o CST conforme a tabela da NT 009.",
                )
            )
        elif not _RE_CST.match(cst):
            achados.append(
                _achado(
                    "NFSE006",
                    "erro",
                    "CST",
                    f"CST '{cst}' não tem 3 dígitos.",
                    "Usar o CST de 3 dígitos da tabela oficial.",
                )
            )
        if not campos["c_class_trib"]:
            achados.append(
                _achado(
                    "NFSE003",
                    "erro",
                    "cClassTrib",
                    "Falta o cClassTrib.",
                    "Informar o cClassTrib correspondente ao CST e à operação.",
                )
            )
        elif not _RE_CODIGO_6.match(campos["c_class_trib"]):
            achados.append(
                _achado(
                    "NFSE006",
                    "erro",
                    "cClassTrib",
                    f"cClassTrib '{campos['c_class_trib']}' não tem 6 dígitos.",
                    "Usar o cClassTrib de 6 dígitos da tabela oficial.",
                )
            )
        if dispensa_grupo and campos["tem_grupo_ibs_cbs"]:
            achados.append(
                _achado(
                    "NFSE005",
                    "erro",
                    "gIBSCBS",
                    f"CST {cst} dispensa o grupo de tributação, mas o "
                    "gIBSCBS foi informado — a nota é recusada por isso.",
                    "Remover o grupo gIBSCBS (e o cIndOp) para este CST.",
                )
            )
        if not dispensa_grupo:
            if not campos["c_ind_op"]:
                achados.append(
                    _achado(
                        "NFSE004",
                        "erro",
                        "cIndOp",
                        "Falta o cIndOp.",
                        "Informar o indicador de operação do Anexo VII.",
                    )
                )
            elif not _RE_CODIGO_6.match(campos["c_ind_op"]):
                achados.append(
                    _achado(
                        "NFSE006",
                        "erro",
                        "cIndOp",
                        f"cIndOp '{campos['c_ind_op']}' não tem 6 dígitos.",
                        "Usar o cIndOp de 6 dígitos do Anexo VII.",
                    )
                )
            if campos["tem_grupo_ibs_cbs"] and (campos["v_ibs"] is None or campos["v_cbs"] is None):
                faltam = [
                    nome
                    for nome, valor in (("vIBS", campos["v_ibs"]), ("vCBS", campos["v_cbs"]))
                    if valor is None
                ]
                achados.append(
                    _achado(
                        "NFSE007",
                        "alerta",
                        "/".join(faltam),
                        f"Grupo gIBSCBS sem {' e '.join(faltam)}.",
                        "Informar os valores de IBS e CBS calculados.",
                    )
                )
            if campos["tem_grupo_ibs_cbs"] and not campos["ver_calc_ibs_cbs"]:
                achados.append(
                    _achado(
                        "NFSE019",
                        "alerta",
                        "verCalcIBSCBS",
                        "Falta a versão do cálculo do IBS/CBS.",
                        "Informar verCalcIBSCBS conforme a NT 009.",
                    )
                )

    # --- Simples Nacional ----------------------------------------------
    if campos["op_simp_nac"] in OP_SIMP_OPTANTE:
        faltam = [
            nome
            for nome, valor in (
                ("regApIBSCBSSN", campos["reg_ap_ibs_cbs_sn"]),
                ("cAtvSN", campos["c_atv_sn"]),
            )
            if not valor
        ]
        if faltam:
            achados.append(
                _achado(
                    "NFSE008",
                    "alerta",
                    "/".join(faltam),
                    "Prestador optante do Simples sem "
                    + " e ".join(faltam)
                    + " (campos do release 4, 24/12/2026).",
                    "Informar o regime de apuração e o código de atividade "
                    "do Simples quando o release entrar.",
                )
            )
    if campos["reg_ap_ibs_cbs_sn"] and campos["reg_ap_ibs_cbs_sn"] not in ("1", "2", "3"):
        achados.append(
            _achado(
                "NFSE009",
                "erro",
                "regApIBSCBSSN",
                f"regApIBSCBSSN '{campos['reg_ap_ibs_cbs_sn']}' fora de 1, 2 ou 3.",
                "Usar 1 (IBS/CBS pelo Simples), 2 (CBS pelo Simples) ou 3 (regime regular).",
            )
        )
    if campos["c_atv_sn"]:
        try:
            atv = int(campos["c_atv_sn"])
            valida = 7 <= atv <= 14 or atv == 90
        except ValueError:
            valida = False
        if not valida:
            achados.append(
                _achado(
                    "NFSE009",
                    "erro",
                    "cAtvSN",
                    f"cAtvSN '{campos['c_atv_sn']}' fora da faixa 7–14 e 90.",
                    "Usar o código de atividade do Simples da NT 009.",
                )
            )

    # --- Locação / condomínio ------------------------------------------
    c_trib = (campos["c_trib_nac"] or "").replace(".", "")
    fato_novo = c_trib.startswith("990")  # 99.02 a 99.05 e vizinhos
    if fato_novo and not (campos["tem_locacao"] or campos["tem_condominio"]):
        achados.append(
            _achado(
                "NFSE010",
                "alerta",
                "gLocacao/gCondominio",
                f"cTribNac {campos['c_trib_nac']} é fato gerador novo "
                "(locação/condomínio) sem o grupo correspondente.",
                "Informar o grupo de locação/imóvel ou de condomínio da NT 009.",
            )
        )
    for grupo in ("gLocacao", "gCondominio"):
        elemento = primeiro(raiz, grupo)
        if elemento is not None and len(list(elemento)) == 0 and not (elemento.text or "").strip():
            achados.append(
                _achado(
                    "NFSE010",
                    "alerta",
                    grupo,
                    f"Grupo {grupo} presente, mas vazio.",
                    f"Preencher os campos do {grupo} ou remover o grupo.",
                )
            )

    # --- Identificação e valores ---------------------------------------
    chave = campos["chave"]
    if not chave:
        achados.append(
            _achado(
                "NFSE011",
                "alerta",
                "Id",
                "Sem identificador (Id) da nota.",
                "Conferir a chave gerada pelo emissor/Sefin.",
            )
        )
    elif not _RE_CHAVE.match(chave):
        achados.append(
            _achado(
                "NFSE011",
                "alerta",
                "Id",
                "Identificador fora do formato alfanumérico esperado.",
                "Conferir a chave: no 1.02 ela inclui a série (alfanumérica).",
            )
        )
    documento = campos["prestador_documento"]
    digitos = _so_digitos(documento)
    if not documento:
        achados.append(
            _achado(
                "NFSE012",
                "erro",
                "prest/CNPJ",
                "Prestador sem CNPJ/CPF.",
                "Informar o documento do prestador.",
            )
        )
    elif len(digitos) == 14 and not cnpj_valido(documento):
        achados.append(
            _achado(
                "NFSE012",
                "erro",
                "prest/CNPJ",
                "CNPJ do prestador com dígito verificador inválido.",
                "Corrigir o CNPJ do prestador.",
            )
        )
    elif len(digitos) == 11 and not cpf_valido(documento):
        achados.append(
            _achado(
                "NFSE012",
                "erro",
                "prest/CPF",
                "CPF do prestador com dígito verificador inválido.",
                "Corrigir o CPF do prestador.",
            )
        )
    elif len(digitos) not in (11, 14):
        achados.append(
            _achado(
                "NFSE012",
                "erro",
                "prest/CNPJ",
                "Documento do prestador sem 11 (CPF) nem 14 (CNPJ) dígitos.",
                "Corrigir o documento do prestador.",
            )
        )
    if not campos["tomador_documento"]:
        achados.append(
            _achado(
                "NFSE020",
                "alerta",
                "toma/CNPJ",
                "Tomador sem CNPJ/CPF identificado.",
                "Confirmar se é consumidor final não identificado.",
            )
        )
    valor = _decimal(campos["valor_servico"])
    if valor is None:
        achados.append(
            _achado(
                "NFSE013",
                "erro",
                "vServ",
                "Valor do serviço ausente ou ilegível.",
                "Informar vServ/vLiq da nota.",
            )
        )
    elif valor <= 0:
        achados.append(
            _achado(
                "NFSE013",
                "erro",
                "vServ",
                f"Valor do serviço não positivo: {valor}.",
                "Corrigir o valor do serviço.",
            )
        )
    emissao = _data(campos["data_emissao"]) or _data(campos["data_competencia"])
    if emissao is None:
        achados.append(
            _achado(
                "NFSE014",
                "alerta",
                "dhEmi/dCompet",
                "Sem data de emissão/competência legível.",
                "Informar dhEmi/dCompet no formato ISO.",
            )
        )
    elif emissao > referencia:
        achados.append(
            _achado(
                "NFSE014",
                "alerta",
                "dhEmi",
                f"Data {emissao.isoformat()} depois da referência {referencia.isoformat()}.",
                "Conferir a data de emissão da nota.",
            )
        )
    municipio = _so_digitos(campos["municipio_codigo"])
    if campos["municipio_codigo"] and len(municipio) != 7:
        achados.append(
            _achado(
                "NFSE015",
                "alerta",
                "cLocEmi",
                "Código de município sem 7 dígitos (padrão IBGE).",
                "Usar o código IBGE de 7 dígitos do município.",
            )
        )
    return achados


def _veredito(achados: list[dict], invalida: bool = False) -> str:
    if invalida:
        return "invalida"
    if any(a["severidade"] == "erro" for a in achados):
        return "desconforme"
    if any(a["severidade"] == "alerta" for a in achados):
        return "conforme_com_alertas"
    return "conforme"


def checar_xml(xml: bytes | str, nome: str = "nota.xml", referencia: date | None = None) -> dict:
    """Confere uma nota. XML hostil/malformado vira veredito, nunca exceção."""
    referencia = referencia or date.today()
    try:
        raiz = parse_xml_seguro(xml)
    except XmlInvalido as exc:
        return {
            "nome": nome,
            "veredito": "invalida",
            "leiaute": None,
            "campos": {},
            "achados": [
                {
                    "regra": "XML",
                    "titulo": "XML recusado na leitura segura",
                    "severidade": "erro",
                    "campo": exc.codigo,
                    "mensagem": exc.mensagem,
                    "corrigir": "Enviar o XML original da NFS-e/DPS, sem DTD/entidades.",
                    "fonte": "Política de leitura segura desta API (anti-XXE)",
                    "data_regra": DATA_REGRAS,
                }
            ],
        }
    campos = extrair(raiz)
    achados = _conferir_campos(raiz, campos, referencia)
    return {
        "nome": nome,
        "veredito": _veredito(achados),
        "leiaute": campos["leiaute"],
        "campos": campos,
        "achados": achados,
    }


def checar_lote(notas: Sequence[tuple[str, bytes | str]], referencia: date | None = None) -> dict:
    """Confere o lote inteiro e resume: vereditos, leiautes e faltas."""
    referencia = referencia or date.today()
    resultados = [checar_xml(xml, nome=nome, referencia=referencia) for nome, xml in notas]
    chaves: Counter[str] = Counter(
        r["campos"]["chave"] for r in resultados if r["campos"].get("chave")
    )
    for resultado in resultados:
        chave = resultado["campos"].get("chave")
        if chave and chaves[chave] > 1:
            resultado["achados"].append(
                _achado(
                    "NFSE016",
                    "alerta",
                    "Id",
                    f"Chave repetida {chaves[chave]} vezes no lote.",
                    "Remover a duplicata ou conferir se são notas distintas.",
                )
            )
            resultado["veredito"] = _veredito(resultado["achados"])
    por_veredito = Counter(r["veredito"] for r in resultados)
    por_leiaute = Counter(r["leiaute"] or "ilegível" for r in resultados)
    faltas = Counter(
        a["regra"] for r in resultados for a in r["achados"] if a["severidade"] != "info"
    )
    return {
        "data_referencia": referencia.isoformat(),
        "versao_regras": DATA_REGRAS,
        "resumo": {
            "total": len(resultados),
            "por_veredito": dict(sorted(por_veredito.items())),
            "por_leiaute": dict(sorted(por_leiaute.items())),
            "principais_faltas": [
                {
                    "regra": regra_id,
                    "titulo": regra(regra_id)["titulo"]
                    if regra_id != "XML"
                    else "XML recusado na leitura segura",
                    "ocorrencias": quantidade,
                }
                for regra_id, quantidade in faltas.most_common()
            ],
        },
        "resultados": resultados,
        "aviso": (
            "Conferência de presença e coerência dos campos da NT 009 "
            "(leiaute 1.02) — não substitui a validação oficial de "
            "schema (XSD) nem as regras da Sefin Nacional/ADN. "
            "Adequação recomendada até 01/01/2027."
        ),
    }


def nomes_das_tags(xml: bytes | str) -> list[str]:
    """Utilitário de diagnóstico (fuzz/testes): tags locais do documento."""
    raiz = parse_xml_seguro(xml)
    return sorted({nome_local(el.tag) for el in raiz.iter()})
