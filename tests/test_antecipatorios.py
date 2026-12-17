"""Testes antecipatórios (A109, 17/12/2026): metamórfico de
documento, golden de CNPJ/CPF e combinatorial de entradas hostis."""

from nfse_checa.core.checa import cnpj_valido, cpf_valido


def test_metamorfico_formatacao_nao_muda_o_veredito():
    assert cnpj_valido("11.222.333/0001-81") == cnpj_valido("11222333000181")
    assert cpf_valido("529.982.247-25") == cpf_valido("52998224725")


def test_golden_documentos_conhecidos():
    assert cnpj_valido("11222333000181") is True
    assert cpf_valido("52998224725") is True
    assert cnpj_valido("11222333000182") is False


def test_combinatorial_entradas_hostis_reprovam_sem_excecao():
    for valor in ["", "abc", "0" * 14, "1" * 11, "<script>", "11.222.333/0001"]:
        assert cnpj_valido(valor) is False
        assert cpf_valido(valor) is False
