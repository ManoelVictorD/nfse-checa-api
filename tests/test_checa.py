from datetime import date

from nfse_checa.core.checa import checar_lote, checar_xml, cnpj_valido, cpf_valido
from nfse_checa.core.exemplos import (
    CONFORME_102,
    EXEMPLOS,
    ISENTO_COM_GRUPO,
    SEM_IBS_CBS_101,
    SIMPLES_SEM_CAMPOS,
    XXE_EXEMPLO,
)

REFERENCIA = date(2026, 12, 14)


def regras_de(resultado):
    return {a["regra"] for a in resultado["achados"]}


def test_conforme_102_sem_achados():
    resultado = checar_xml(CONFORME_102, referencia=REFERENCIA)
    assert resultado["veredito"] == "conforme"
    assert resultado["leiaute"] == "1.02"
    assert resultado["achados"] == []


def test_sem_ibs_cbs_alerta_em_dezembro():
    resultado = checar_xml(SEM_IBS_CBS_101, referencia=REFERENCIA)
    assert resultado["veredito"] == "conforme_com_alertas"
    assert {"NFSE001", "NFSE018"} <= regras_de(resultado)


def test_sem_ibs_cbs_erro_a_partir_de_2027():
    resultado = checar_xml(SEM_IBS_CBS_101, referencia=date(2027, 1, 1))
    assert resultado["veredito"] == "desconforme"
    achado = next(a for a in resultado["achados"] if a["regra"] == "NFSE001")
    assert achado["severidade"] == "erro"
    assert achado["fonte"] and achado["data_regra"] == "2026-12-14"


def test_simples_sem_campos_novos():
    resultado = checar_xml(SIMPLES_SEM_CAMPOS, referencia=REFERENCIA)
    assert "NFSE008" in regras_de(resultado)


def test_isento_com_grupo_e_erro():
    resultado = checar_xml(ISENTO_COM_GRUPO, referencia=REFERENCIA)
    assert resultado["veredito"] == "desconforme"
    assert "NFSE005" in regras_de(resultado)


def test_xxe_vira_invalida_sem_excecao():
    resultado = checar_xml(XXE_EXEMPLO, referencia=REFERENCIA)
    assert resultado["veredito"] == "invalida"
    assert resultado["achados"][0]["campo"] == "xml_com_dtd_ou_entidade"


def test_leiaute_inferido_por_campos():
    xml = CONFORME_102.replace(' versao="1.02"', "")
    resultado = checar_xml(xml, referencia=REFERENCIA)
    assert resultado["leiaute"] == "1.02"
    assert "inferido" in resultado["campos"]["leiaute_origem"]


def test_serie_alfanumerica_aceita():
    resultado = checar_xml(CONFORME_102, referencia=REFERENCIA)
    assert resultado["campos"]["serie"] == "ABC1"
    assert "NFSE011" not in regras_de(resultado)


def test_cst_formato_errado():
    xml = CONFORME_102.replace("<CST>000</CST>", "<CST>00</CST>")
    assert "NFSE006" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_cclass_ausente():
    xml = CONFORME_102.replace("<cClassTrib>000001</cClassTrib>", "")
    assert "NFSE003" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_cindop_ausente():
    xml = CONFORME_102.replace("<cIndOp>100301</cIndOp>", "")
    assert "NFSE004" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_valores_ibs_cbs_ausentes():
    xml = CONFORME_102.replace("<vIBS>1.00</vIBS>", "")
    assert "NFSE007" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_ver_calc_ausente():
    xml = CONFORME_102.replace("<verCalcIBSCBS>1.0</verCalcIBSCBS>", "")
    assert "NFSE019" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_cnpj_invalido():
    xml = CONFORME_102.replace("11222333000181", "11222333000182")
    assert "NFSE012" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_valor_zero():
    xml = CONFORME_102.replace("<vServ>1000.00</vServ>", "<vServ>0.00</vServ>")
    assert "NFSE013" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_data_futura():
    xml = CONFORME_102.replace("2026-12-10T10:00:00-03:00", "2027-06-10T10:00:00-03:00")
    assert "NFSE014" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_municipio_fora_do_formato():
    xml = CONFORME_102.replace("<cLocEmi>3106200</cLocEmi>", "<cLocEmi>31062</cLocEmi>")
    assert "NFSE015" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_documento_desconhecido():
    resultado = checar_xml("<nota><valor>10</valor></nota>", referencia=REFERENCIA)
    assert "NFSE017" in regras_de(resultado)
    assert resultado["veredito"] == "desconforme"


def test_reg_ap_fora_da_faixa():
    xml = SIMPLES_SEM_CAMPOS.replace(
        "</IBSCBS>", "<regApIBSCBSSN>9</regApIBSCBSSN><cAtvSN>99</cAtvSN></IBSCBS>"
    )
    resultado = checar_xml(xml, referencia=REFERENCIA)
    assert "NFSE009" in regras_de(resultado)
    assert "NFSE008" not in regras_de(resultado)


def test_locacao_sem_grupo():
    xml = CONFORME_102.replace("<cTribNac>010701</cTribNac>", "<cTribNac>990201</cTribNac>")
    assert "NFSE010" in regras_de(checar_xml(xml, referencia=REFERENCIA))


def test_lote_resumo_e_duplicada():
    relatorio = checar_lote(
        [("a.xml", CONFORME_102), ("b.xml", CONFORME_102), ("c.xml", SEM_IBS_CBS_101)],
        referencia=REFERENCIA,
    )
    assert relatorio["resumo"]["total"] == 3
    assert relatorio["resumo"]["por_leiaute"] == {"1.01": 1, "1.02": 2}
    duplicadas = [r for r in relatorio["resultados"] if "NFSE016" in regras_de(r)]
    assert len(duplicadas) == 2
    assert relatorio["resumo"]["principais_faltas"]


def test_lote_exemplos_todos_os_vereditos():
    relatorio = checar_lote([(e["nome"], e["xml"]) for e in EXEMPLOS], referencia=REFERENCIA)
    vereditos = {r["nome"]: r["veredito"] for r in relatorio["resultados"]}
    assert vereditos["conforme-1.02.xml"] == "conforme"
    assert vereditos["ataque-xxe.xml"] == "invalida"
    assert vereditos["isento-com-grupo.xml"] == "desconforme"


def test_cnpj_cpf_digitos():
    assert cnpj_valido("11.222.333/0001-81")
    assert not cnpj_valido("11.222.333/0001-82")
    assert not cnpj_valido("11111111111111")
    assert cpf_valido("529.982.247-25")
    assert not cpf_valido("529.982.247-26")
