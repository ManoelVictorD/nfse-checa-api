from fastapi.testclient import TestClient

from nfse_checa.app import create_app
from nfse_checa.config import Config
from nfse_checa.core.exemplos import CONFORME_102


def test_corpo_grande_413():
    cliente = TestClient(create_app(Config(max_body_bytes=100)), raise_server_exceptions=False)
    resposta = cliente.post("/v1/checar", json={"notas": [{"xml": CONFORME_102}]})
    assert resposta.status_code == 413


def test_rate_limit_429():
    cliente = TestClient(create_app(Config(rate_limit_por_minuto=3)), raise_server_exceptions=False)
    codigos = [cliente.get("/v1/regras").status_code for _ in range(5)]
    assert 429 in codigos


def test_lote_acima_do_teto_422():
    cliente = TestClient(create_app(Config(max_notas_lote=2)), raise_server_exceptions=False)
    resposta = cliente.post("/v1/checar", json={"notas": [{"xml": CONFORME_102}] * 3})
    assert resposta.status_code == 422


def test_entrada_hostil_nao_quebra(client):
    for corpo in (
        {"notas": [{"xml": "<script>alert(1)</script>"}]},
        {"notas": [{"xml": "a" * 300_000}]},
        {"notas": "nao-e-lista"},
        {"notas": [42]},
    ):
        resposta = client.post("/v1/checar", json=corpo)
        assert resposta.status_code in (200, 422)
        assert "Traceback" not in resposta.text


def test_nome_hostil_e_truncado(client):
    resposta = client.post(
        "/v1/checar",
        json={"notas": [{"nome": "<script>" * 100, "xml": CONFORME_102}]},
    )
    assert resposta.status_code == 200
    assert len(resposta.json()["resultados"][0]["nome"]) <= 200


def test_prod_sem_chave_nao_sobe(monkeypatch):
    monkeypatch.setenv("NFSE_ENV", "prod")
    monkeypatch.delenv("NFSE_API_KEY", raising=False)
    try:
        Config.do_ambiente()
        raise AssertionError("prod sem chave deveria falhar (fail-closed)")
    except RuntimeError:
        pass  # producao sem chave recusada: e o comportamento sob teste
