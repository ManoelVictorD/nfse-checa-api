import pytest

from nfse_checa.core.exemplos import CONFORME_102, XXE_EXEMPLO
from nfse_checa.core.xmlseguro import (
    MAX_XML_BYTES,
    XmlInvalido,
    nome_local,
    parse_xml_seguro,
    texto_de,
)

BILLION_LAUGHS = """<?xml version="1.0"?>
<!DOCTYPE lolz [
 <!ENTITY lol "lollollollollollollollollollol">
 <!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
 <!ENTITY lol3 "&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;">
]>
<DPS><infDPS Id="x"><prest><CNPJ>&lol3;</CNPJ></prest></infDPS></DPS>
"""


def test_parse_ok_namespace():
    raiz = parse_xml_seguro(CONFORME_102)
    assert nome_local(raiz.tag) == "DPS"
    assert texto_de(raiz, "CST") == "000"


def test_xxe_recusado():
    with pytest.raises(XmlInvalido) as erro:
        parse_xml_seguro(XXE_EXEMPLO)
    assert erro.value.codigo == "xml_com_dtd_ou_entidade"


def test_billion_laughs_recusado():
    with pytest.raises(XmlInvalido):
        parse_xml_seguro(BILLION_LAUGHS)


def test_entidade_interna_recusada():
    xml = '<!DOCTYPE DPS [<!ENTITY a "b">]><DPS>&a;</DPS>'
    with pytest.raises(XmlInvalido):
        parse_xml_seguro(xml)


def test_xml_stylesheet_recusado():
    xml = '<?xml-stylesheet type="text/xsl" href="https://exemplo.invalid/x.xsl"?><DPS/>'
    with pytest.raises(XmlInvalido):
        parse_xml_seguro(xml)


def test_instrucao_estranha_recusada():
    with pytest.raises(XmlInvalido):
        parse_xml_seguro("<?php echo 1; ?><DPS/>")


def test_vazio_recusado():
    with pytest.raises(XmlInvalido):
        parse_xml_seguro("   ")


def test_grande_demais_recusado():
    with pytest.raises(XmlInvalido) as erro:
        parse_xml_seguro("<DPS>" + "a" * (MAX_XML_BYTES + 1) + "</DPS>")
    assert erro.value.codigo == "xml_grande_demais"


def test_malformado_recusado_sem_vazar_detalhe():
    with pytest.raises(XmlInvalido) as erro:
        parse_xml_seguro("<DPS><infDPS></DPS>")
    assert erro.value.codigo == "xml_malformado"
    assert "line" not in erro.value.mensagem


def test_profundidade_recusada():
    xml = "<a>" * 80 + "</a>" * 80
    with pytest.raises(XmlInvalido):
        parse_xml_seguro(xml)


def test_muitos_elementos_recusado():
    xml = "<DPS>" + "<x/>" * 10_001 + "</DPS>"
    with pytest.raises(XmlInvalido):
        parse_xml_seguro(xml)


def test_xinclude_recusado():
    xml = (
        '<DPS xmlns:xi="http://www.w3.org/2001/XInclude">'
        '<xi:include href="file:///etc/passwd"/></DPS>'
    )
    with pytest.raises(XmlInvalido):
        parse_xml_seguro(xml)


def test_byte_nulo_recusado():
    with pytest.raises(XmlInvalido):
        parse_xml_seguro(b"<DPS>\x00</DPS>")


def test_bytes_e_texto_equivalentes():
    assert nome_local(parse_xml_seguro(CONFORME_102.encode()).tag) == "DPS"
