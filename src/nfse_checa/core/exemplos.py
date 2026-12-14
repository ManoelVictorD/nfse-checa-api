"""XMLs de exemplo FICTÍCIOS para testar a conferência sem nota real.

Os documentos abaixo são ilustrativos: CNPJ/CPF são os exemplos clássicos
de dígito verificador, valores e chaves são inventados e a organização dos
campos segue o espírito do leiaute — não são XML oficial de emissão e não
devem ser enviados à Sefin. Servem para ver cada veredito funcionando.
"""

from __future__ import annotations

_CABECA = """<DPS versao="{versao}" xmlns="http://www.sped.fazenda.gov.br/nfse">
  <infDPS Id="{chave}">
    <tpAmb>2</tpAmb>
    <dhEmi>2026-12-10T10:00:00-03:00</dhEmi>
    <serie>{serie}</serie>
    <nDPS>{numero}</nDPS>
    <dCompet>2026-12-10</dCompet>
    <cLocEmi>3106200</cLocEmi>
    <prest>
      <CNPJ>11222333000181</CNPJ>
      <regTrib><opSimpNac>{op_simp}</opSimpNac></regTrib>
    </prest>
    <toma><CPF>52998224725</CPF></toma>
    <serv>
      <cTribNac>010701</cTribNac>
      <xDescServ>Servico de exemplo (ficticio)</xDescServ>
    </serv>
    <valores><vServ>1000.00</vServ></valores>
"""

_RODAPE = """  </infDPS>
</DPS>
"""

CONFORME_102 = (
    _CABECA.format(
        versao="1.02",
        chave="DPS3106200ABC112222333000181000000000123",
        serie="ABC1",
        numero="123",
        op_simp="1",
    )
    + """    <IBSCBS>
      <CST>000</CST>
      <cClassTrib>000001</cClassTrib>
      <cIndOp>100301</cIndOp>
      <verCalcIBSCBS>1.0</verCalcIBSCBS>
      <gIBSCBS>
        <vBC>1000.00</vBC>
        <vIBS>1.00</vIBS>
        <vCBS>9.00</vCBS>
      </gIBSCBS>
    </IBSCBS>
"""
    + _RODAPE
)

SEM_IBS_CBS_101 = (
    _CABECA.format(
        versao="1.01",
        chave="DPS310620011222333000181000000000124",
        serie="1",
        numero="124",
        op_simp="1",
    )
    + _RODAPE
)

SIMPLES_SEM_CAMPOS = (
    _CABECA.format(
        versao="1.02",
        chave="DPS3106200ABC311222333000181000000000125",
        serie="ABC3",
        numero="125",
        op_simp="3",
    )
    + """    <IBSCBS>
      <CST>000</CST>
      <cClassTrib>000001</cClassTrib>
      <cIndOp>100301</cIndOp>
      <verCalcIBSCBS>1.0</verCalcIBSCBS>
      <gIBSCBS><vBC>1000.00</vBC><vIBS>1.00</vIBS><vCBS>9.00</vCBS></gIBSCBS>
    </IBSCBS>
"""
    + _RODAPE
)

ISENTO_COM_GRUPO = (
    _CABECA.format(
        versao="1.02",
        chave="DPS3106200ABC111222333000181000000000126",
        serie="ABC1",
        numero="126",
        op_simp="1",
    )
    + """    <IBSCBS>
      <CST>400</CST>
      <cClassTrib>400001</cClassTrib>
      <gIBSCBS><vBC>1000.00</vBC><vIBS>0.00</vIBS><vCBS>0.00</vCBS></gIBSCBS>
    </IBSCBS>
"""
    + _RODAPE
)

# Exemplo de ATAQUE (rotulado): entidade externa clássica de XXE. A leitura
# segura recusa antes de qualquer acesso — o endereço nunca é buscado.
XXE_EXEMPLO = """<?xml version="1.0"?>
<!DOCTYPE DPS [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>
<DPS><infDPS Id="x"><prest><CNPJ>&xxe;</CNPJ></prest></infDPS></DPS>
"""

EXEMPLOS: list[dict] = [
    {
        "nome": "conforme-1.02.xml",
        "descricao": "DPS 1.02 completa: CST, cClassTrib, cIndOp e gIBSCBS.",
        "dados_de_exemplo": True,
        "xml": CONFORME_102,
    },
    {
        "nome": "sem-ibs-cbs-1.01.xml",
        "descricao": "DPS 1.01 sem IBS/CBS: a desconformidade típica de dezembro/2026.",
        "dados_de_exemplo": True,
        "xml": SEM_IBS_CBS_101,
    },
    {
        "nome": "simples-sem-campos.xml",
        "descricao": "Optante do Simples sem regApIBSCBSSN/cAtvSN (release 4).",
        "dados_de_exemplo": True,
        "xml": SIMPLES_SEM_CAMPOS,
    },
    {
        "nome": "isento-com-grupo.xml",
        "descricao": "CST 400 (isenção) trazendo gIBSCBS: recusa na NT 009.",
        "dados_de_exemplo": True,
        "xml": ISENTO_COM_GRUPO,
    },
    {
        "nome": "ataque-xxe.xml",
        "descricao": "Tentativa de XXE (exemplo de ataque): recusada na leitura segura.",
        "dados_de_exemplo": True,
        "xml": XXE_EXEMPLO,
    },
]
