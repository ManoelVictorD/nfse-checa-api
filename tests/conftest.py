from datetime import date

import pytest
from fastapi.testclient import TestClient

from nfse_checa.app import create_app
from nfse_checa.config import Config

REFERENCIA = date(2026, 12, 14)


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app(Config()), raise_server_exceptions=False)
