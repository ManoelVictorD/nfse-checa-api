"""ESP-11, ESP-12 e ESP-14 de 29/12/2026 sobre a API real.

Corrida no limite de uso: o teto por minuto e disputado em paralelo
com barreira de largada e precisa admitir exatamente o teto, sobre a
linha de base sequencial. Poluicao de parametro: nome e data duplicados
na consulta, chave duplicada no corpo JSON e cookie que nao autentica.
Objeto com dois escopos: a chave certa confere, a chave errada nao
confere nem le o lote alheio, porque nada fica guardado. Caso de uso e
adivinhacao de erro fecham sobre o veredito da nota.
"""

import threading

from fastapi.testclient import TestClient

from nfse_checa.app import RateLimit, create_app
from nfse_checa.config import Config
from nfse_checa.core.exemplos import CONFORME_102


def test_corrida_no_teto_por_minuto_admite_exatamente_o_teto():
    sequencial = RateLimit(5)
    assert [sequencial.permitir("cliente") for _ in range(7)] == [
        True,
        True,
        True,
        True,
        True,
        False,
        False,
    ]
    limite = RateLimit(5)
    resultados = []
    barreira = threading.Barrier(20)

    def disputar():
        barreira.wait(timeout=10)
        resultados.append(limite.permitir("cliente"))

    fios = [threading.Thread(target=disputar) for _ in range(20)]
    for fio in fios:
        fio.start()
    for fio in fios:
        fio.join(timeout=30)
    assert len(resultados) == 20
    assert sum(resultados) == 5


def test_poluicao_de_parametro_consulta_corpo_e_cookie(client):
    resposta = client.post(
        "/v1/checar/xml?nome=primeira.xml&nome=segunda.xml"
        "&data_referencia=2026-12-14&data_referencia=2020-01-01",
        content=CONFORME_102.encode(),
        headers={"Content-Type": "application/xml"},
    )
    assert resposta.status_code == 200
    assert resposta.json()["resultado"]["nome"] == "segunda.xml"
    assert resposta.json()["data_referencia"] == "2020-01-01"

    corpo = '{"notas": [], "notas": [{"nome": "a.xml", "xml": ' + _json_texto(CONFORME_102) + "}]}"
    resposta = client.post(
        "/v1/checar",
        content=corpo.encode(),
        headers={"Content-Type": "application/json"},
    )
    assert resposta.status_code == 200
    assert resposta.json()["resumo"]["total"] == 1

    com_cookie = client.post(
        "/v1/checar",
        json={"notas": [{"nome": "a.xml", "xml": CONFORME_102}]},
        headers={"Cookie": "x-api-key=qualquer; x-api-key=outra"},
    )
    assert com_cookie.status_code == 200


def _json_texto(texto):
    import json

    return json.dumps(texto)


def test_dois_escopos_chave_certa_confere_chave_errada_nao():
    app = create_app(Config(ambiente="prod", api_key="chave-do-operador"))
    cliente = TestClient(app, raise_server_exceptions=False)
    lote = {"notas": [{"nome": "a.xml", "xml": CONFORME_102}]}
    certa = cliente.post("/v1/checar", json=lote, headers={"X-API-Key": "chave-do-operador"})
    errada = cliente.post("/v1/checar", json=lote, headers={"X-API-Key": "chave-de-outro"})
    sem_chave = cliente.post("/v1/checar", json=lote)
    assert certa.status_code == 200
    assert errada.status_code == 401
    assert sem_chave.status_code == 401


def test_caso_de_uso_contador_confere_lote_e_corrige(client):
    resposta = client.post(
        "/v1/checar",
        json={
            "data_referencia": "2026-12-14",
            "notas": [{"nome": "a.xml", "xml": CONFORME_102}],
        },
    )
    assert resposta.status_code == 200
    assert resposta.json()["resultados"][0]["veredito"] == "conforme"


def test_adivinhacao_de_erro_lote_data_e_xml(client):
    assert client.post("/v1/checar", json={"notas": []}).status_code == 422
    assert (
        client.post(
            "/v1/checar",
            json={"data_referencia": "14/12/2026", "notas": [{"xml": CONFORME_102}]},
        ).status_code
        == 422
    )
    quebrado = client.post(
        "/v1/checar/xml",
        content=b"<nota><sem-fecho",
        headers={"Content-Type": "application/xml"},
    )
    assert quebrado.status_code == 200
    assert quebrado.json()["resultado"]["veredito"] == "invalida"
    grande = client.post(
        "/v1/checar",
        json={"notas": [{"xml": CONFORME_102}] * 101},
    )
    assert grande.status_code == 422
