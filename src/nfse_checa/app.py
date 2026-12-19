"""API HTTP do nfse-checa-api (FastAPI, OpenAPI em /openapi.json).

O corpo de cada POST é lido em fluxo com teto de bytes — inclusive sem
``Content-Length`` (chunked) — porque o lote é XML de terceiros e o limite
precisa valer antes do parsing, não depois. Nada do XML enviado é gravado
nem logado: a conferência é em memória e a resposta é o veredito.
"""

from __future__ import annotations

import hmac
import json
import logging
import time
import uuid
from collections import defaultdict, deque
from datetime import date
from threading import Lock
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from . import __version__
from .config import Config
from .core.checa import checar_lote, checar_xml
from .core.exemplos import EXEMPLOS
from .core.regras import catalogo
from .core.xmlseguro import MAX_XML_BYTES

AVISO = (
    "Conferência de presença e coerência dos campos da NT 009 (leiaute "
    "1.02) — não substitui a validação oficial de schema (XSD) nem as "
    "regras da Sefin Nacional/ADN. Adequação recomendada até 01/01/2027."
)

_SCHEMA_LOTE = {
    "requestBody": {
        "required": True,
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "required": ["notas"],
                    "properties": {
                        "data_referencia": {
                            "type": "string",
                            "format": "date",
                            "description": "Data da conferência (padrão: hoje).",
                        },
                        "notas": {
                            "type": "array",
                            "maxItems": 100,
                            "items": {
                                "type": "object",
                                "required": ["xml"],
                                "properties": {
                                    "nome": {"type": "string", "maxLength": 200},
                                    "xml": {"type": "string", "maxLength": MAX_XML_BYTES},
                                },
                            },
                        },
                    },
                }
            }
        },
    }
}


class RateLimit:
    def __init__(self, por_minuto: int) -> None:
        self.limite = por_minuto
        self._janelas: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def permitir(self, chave: str) -> bool:
        agora = time.monotonic()
        with self._lock:
            if len(self._janelas) > 10_000:
                for k in [k for k, j in self._janelas.items() if not j or agora - j[-1] > 60]:
                    del self._janelas[k]
                while len(self._janelas) > 10_000 and chave not in self._janelas:
                    self._janelas.pop(next(iter(self._janelas)))
            janela = self._janelas[chave]
            while janela and agora - janela[0] > 60:
                janela.popleft()
            if len(janela) >= self.limite:
                return False
            janela.append(agora)
            return True


def create_app(config: Config | None = None) -> FastAPI:
    cfg = config or Config.do_ambiente()
    app = FastAPI(
        title="nfse-checa-api",
        version=__version__,
        description=(
            "Confere NFS-e/DPS em lote nos leiautes 1.01 e 1.02 (NT 009): "
            "detecta o leiaute, aponta o que falta de IBS/CBS (CST, "
            "cClassTrib, cIndOp, gIBSCBS), Simples e locação, com fonte e "
            "data de cada regra. Leitura de XML segura (anti-XXE)."
        ),
        docs_url="/docs" if cfg.docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if cfg.docs else None,
    )
    limite = RateLimit(cfg.rate_limit_por_minuto)
    app.add_middleware(GZipMiddleware, minimum_size=512)
    metricas = {"requisicoes": 0, "erros": 0, "duracao_ms_total": 0.0}

    @app.middleware("http")
    async def protecoes(request: Request, call_next):  # type: ignore[no-untyped-def]
        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > cfg.max_body_bytes:
            return JSONResponse({"detail": "corpo grande demais"}, status_code=413)
        cliente = request.client.host if request.client else "desconhecido"
        if request.url.path.startswith("/v1/") and not limite.permitir(cliente):
            return JSONResponse({"detail": "muitas consultas; aguarde um minuto"}, status_code=429)
        resposta = await call_next(request)
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        resposta.headers["Cache-Control"] = "no-store"
        resposta.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        return resposta

    @app.middleware("http")
    async def observabilidade(request: Request, call_next):  # noqa: ANN001
        """Request-id + log JSON sem PII + métricas RED (ESP-05/20)."""
        inicio = time.monotonic()
        recebido = request.headers.get("x-request-id", "")
        request_id = recebido if recebido.isalnum() and len(recebido) <= 64 else uuid.uuid4().hex
        resposta = await call_next(request)
        duracao = (time.monotonic() - inicio) * 1000
        metricas["requisicoes"] += 1
        metricas["duracao_ms_total"] += duracao
        if resposta.status_code >= 400:
            metricas["erros"] += 1
        resposta.headers["X-Request-ID"] = request_id
        logging.getLogger(__name__ + ".observabilidade").info(
            json.dumps(
                {
                    "request_id": request_id,
                    "metodo": request.method,
                    "rota": request.url.path,
                    "status": resposta.status_code,
                    "duracao_ms": round(duracao, 2),
                },
                ensure_ascii=False,
            )
        )
        return resposta

    def exigir_chave(x_api_key: str | None) -> None:
        if cfg.api_key and not hmac.compare_digest(
            (x_api_key or "").encode(), cfg.api_key.encode()
        ):
            raise HTTPException(status_code=401, detail="chave de API inválida ou ausente")

    @app.exception_handler(Exception)
    async def erro_generico(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse({"detail": "erro interno; tente de novo"}, status_code=500)

    async def ler_corpo(request: Request) -> bytes:
        """Lê o corpo em fluxo com teto — vale também para chunked."""
        partes: list[bytes] = []
        total = 0
        async for pedaco in request.stream():
            total += len(pedaco)
            if total > cfg.max_body_bytes:
                raise HTTPException(status_code=413, detail="corpo grande demais")
            partes.append(pedaco)
        return b"".join(partes)

    def referencia_de(valor: Any) -> date:
        if valor is None:
            return date.today()
        try:
            return date.fromisoformat(str(valor))
        except ValueError:
            raise HTTPException(
                status_code=422, detail="data_referencia inválida (use AAAA-MM-DD)"
            ) from None

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> dict[str, float]:
        """Métricas RED agregadas, sem dado pessoal (ESP-20)."""
        total = metricas["requisicoes"]
        return {
            "requisicoes": total,
            "erros": metricas["erros"],
            "duracao_ms_media": round(metricas["duracao_ms_total"] / total, 2) if total else 0.0,
        }

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "versao": __version__}

    @app.get("/")
    def raiz() -> dict[str, Any]:
        return {
            "nome": "nfse-checa-api",
            "descricao": (
                "Confere NFS-e/DPS em lote (leiautes 1.01 e 1.02, NT 009) "
                "e aponta o que falta de IBS/CBS, com fonte e data."
            ),
            "endpoints": [
                "POST /v1/checar (JSON: {notas: [{nome, xml}], data_referencia})",
                "POST /v1/checar/xml (XML cru de uma nota)",
                "GET /v1/regras",
                "GET /v1/exemplos",
                "GET /openapi.json",
                "GET /health",
            ],
            "limites": {
                "max_notas_lote": cfg.max_notas_lote,
                "max_bytes_por_nota": MAX_XML_BYTES,
                "max_body_bytes": cfg.max_body_bytes,
            },
            "aviso": AVISO,
        }

    @app.get("/v1/regras")
    def regras() -> dict[str, Any]:
        return catalogo()

    @app.get("/v1/exemplos")
    def exemplos() -> dict[str, Any]:
        return {
            "dados_de_exemplo": True,
            "aviso": (
                "XMLs fictícios e ilustrativos para testar a conferência — "
                "não são notas reais nem XML oficial de emissão."
            ),
            "exemplos": EXEMPLOS,
        }

    @app.post("/v1/checar", openapi_extra=_SCHEMA_LOTE)
    async def checar(request: Request, x_api_key: str | None = Header(default=None)) -> Any:
        exigir_chave(x_api_key)
        bruto = await ler_corpo(request)
        try:
            pedido = json.loads(bruto.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise HTTPException(status_code=422, detail="JSON inválido") from None
        if not isinstance(pedido, dict) or not isinstance(pedido.get("notas"), list):
            raise HTTPException(status_code=422, detail="envie {notas: [{nome, xml}, ...]}")
        notas_brutas = pedido["notas"]
        if not notas_brutas:
            raise HTTPException(status_code=422, detail="lote vazio: envie ao menos uma nota")
        if len(notas_brutas) > cfg.max_notas_lote:
            raise HTTPException(
                status_code=422,
                detail=f"lote com mais de {cfg.max_notas_lote} notas; divida o lote",
            )
        notas: list[tuple[str, str]] = []
        for indice, item in enumerate(notas_brutas):
            if not isinstance(item, dict) or not isinstance(item.get("xml"), str):
                raise HTTPException(
                    status_code=422,
                    detail=f"nota {indice + 1} sem campo xml (texto)",
                )
            nome = str(item.get("nome") or f"nota-{indice + 1}.xml")[:200]
            notas.append((nome, item["xml"]))
        return checar_lote(notas, referencia=referencia_de(pedido.get("data_referencia")))

    @app.post("/v1/checar/xml")
    async def checar_um_xml(request: Request, x_api_key: str | None = Header(default=None)) -> Any:
        """Uma nota em XML cru (Content-Type application/xml ou text/xml)."""
        exigir_chave(x_api_key)
        bruto = await ler_corpo(request)
        nome = (request.query_params.get("nome") or "nota.xml")[:200]
        referencia = referencia_de(request.query_params.get("data_referencia"))
        resultado = checar_xml(bruto, nome=nome, referencia=referencia)
        return {"data_referencia": referencia.isoformat(), "resultado": resultado, "aviso": AVISO}

    return app
