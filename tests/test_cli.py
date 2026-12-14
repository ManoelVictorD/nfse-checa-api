import json

from nfse_checa.cli import main
from nfse_checa.core.exemplos import CONFORME_102, SEM_IBS_CBS_101


def test_cli_exemplos(capsys):
    assert main(["exemplos"]) == 0
    saida = capsys.readouterr().out
    assert "FICTÍCIOS" in saida
    assert "conforme-1.02.xml: conforme" in saida


def test_cli_regras(capsys):
    assert main(["regras"]) == 0
    saida = capsys.readouterr().out
    assert "NFSE001" in saida and "fonte:" in saida


def test_cli_checar_arquivos(tmp_path, capsys):
    boa = tmp_path / "boa.xml"
    boa.write_text(CONFORME_102, encoding="utf-8")
    antiga = tmp_path / "antiga.xml"
    antiga.write_text(SEM_IBS_CBS_101, encoding="utf-8")
    assert main(["checar", str(boa), str(antiga), "--data", "2026-12-14"]) == 0
    saida = capsys.readouterr().out
    assert "boa.xml: conforme" in saida
    assert "NFSE001" in saida


def test_cli_checar_json(tmp_path, capsys):
    arquivo = tmp_path / "nota.xml"
    arquivo.write_text(CONFORME_102, encoding="utf-8")
    assert main(["checar", str(arquivo), "--json"]) == 0
    relatorio = json.loads(capsys.readouterr().out)
    assert relatorio["resumo"]["total"] == 1


def test_cli_arquivo_inexistente(tmp_path, capsys):
    assert main(["checar", str(tmp_path / "nao-existe.xml")]) == 2
