from fastapi.testclient import TestClient

from nfse_checa.app import create_app
from nfse_checa.config import Config
from nfse_checa.core.exemplos import CONFORME_102, SEM_IBS_CBS_101, XXE_EXEMPLO


def test_health_e_raiz(client):
    assert client.get("/health").json()["status"] == "ok"
    raiz = client.get("/").json()
    assert raiz["nome"] == "nfse-checa-api"
    assert raiz["limites"]["max_notas_lote"] == 100


def test_headers_de_seguranca(client):
    resposta = client.get("/health")
    assert resposta.headers["x-content-type-options"] == "nosniff"
    assert resposta.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in resposta.headers["content-security-policy"]


def test_regras_com_fonte_e_data(client):
    corpo = client.get("/v1/regras").json()
    assert corpo["quantidade"] == 20
    assert all(r["fonte"] and r["data_regra"] for r in corpo["regras"])


def test_exemplos_rotulados(client):
    corpo = client.get("/v1/exemplos").json()
    assert corpo["dados_de_exemplo"] is True
    assert len(corpo["exemplos"]) == 5


def test_checar_lote(client):
    resposta = client.post(
        "/v1/checar",
        json={
            "data_referencia": "2026-12-14",
            "notas": [
                {"nome": "a.xml", "xml": CONFORME_102},
                {"nome": "b.xml", "xml": SEM_IBS_CBS_101},
            ],
        },
    )
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["resumo"]["total"] == 2
    assert corpo["resultados"][0]["veredito"] == "conforme"


def test_checar_xml_cru(client):
    resposta = client.post(
        "/v1/checar/xml?data_referencia=2026-12-14",
        content=CONFORME_102.encode(),
        headers={"Content-Type": "application/xml"},
    )
    assert resposta.status_code == 200
    assert resposta.json()["resultado"]["veredito"] == "conforme"


def test_checar_xxe_no_lote_nao_derruba(client):
    resposta = client.post("/v1/checar", json={"notas": [{"nome": "x.xml", "xml": XXE_EXEMPLO}]})
    assert resposta.status_code == 200
    assert resposta.json()["resultados"][0]["veredito"] == "invalida"


def test_lote_vazio_422(client):
    assert client.post("/v1/checar", json={"notas": []}).status_code == 422


def test_nota_sem_xml_422(client):
    assert client.post("/v1/checar", json={"notas": [{"nome": "a"}]}).status_code == 422


def test_json_invalido_422(client):
    resposta = client.post(
        "/v1/checar", content=b"{quebrado", headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 422


def test_data_referencia_invalida_422(client):
    resposta = client.post(
        "/v1/checar",
        json={"data_referencia": "14/12/2026", "notas": [{"xml": CONFORME_102}]},
    )
    assert resposta.status_code == 422


def test_openapi_documenta_rotas(client):
    spec = client.get("/openapi.json").json()
    assert "/v1/checar" in spec["paths"]
    assert "/v1/checar/xml" in spec["paths"]
    assert "requestBody" in spec["paths"]["/v1/checar"]["post"]


def test_chave_exigida_quando_configurada():
    cliente = TestClient(
        create_app(Config(api_key="chave-de-teste")), raise_server_exceptions=False
    )
    sem = cliente.post("/v1/checar", json={"notas": [{"xml": CONFORME_102}]})
    assert sem.status_code == 401
    com = cliente.post(
        "/v1/checar",
        json={"notas": [{"xml": CONFORME_102}]},
        headers={"X-API-Key": "chave-de-teste"},
    )
    assert com.status_code == 200
    assert cliente.get("/v1/regras").status_code == 200
