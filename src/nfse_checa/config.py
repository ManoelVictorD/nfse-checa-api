"""Configuração por variável de ambiente (segredo nunca no código)."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _inteiro(nome: str, padrao: int, minimo: int, maximo: int) -> int:
    bruto = os.environ.get(nome, "").strip()
    if not bruto:
        return padrao
    try:
        valor = int(bruto)
    except ValueError:
        return padrao
    return max(minimo, min(maximo, valor))


@dataclass(frozen=True)
class Config:
    ambiente: str = "dev"
    api_key: str | None = None
    rate_limit_por_minuto: int = 60
    max_body_bytes: int = 2_097_152  # 2 MiB: lote de até 100 notas
    max_notas_lote: int = 100
    docs: bool = True

    @classmethod
    def do_ambiente(cls) -> Config:
        ambiente = os.environ.get("NFSE_ENV", "dev").strip().lower()
        api_key = os.environ.get("NFSE_API_KEY", "").strip() or None
        if ambiente == "prod" and not api_key:
            raise RuntimeError(
                "NFSE_ENV=prod exige NFSE_API_KEY (fail-closed: API pública sem chave não sobe)."
            )
        return cls(
            ambiente=ambiente,
            api_key=api_key,
            rate_limit_por_minuto=_inteiro("NFSE_RATE_LIMIT_PER_MINUTE", 60, 1, 10_000),
            max_body_bytes=_inteiro("NFSE_MAX_BODY_BYTES", 2_097_152, 1_024, 33_554_432),
            max_notas_lote=_inteiro("NFSE_MAX_NOTAS_LOTE", 100, 1, 1_000),
            # Docs desligadas em prod por padrão; GETs sem chave são
            # intencionais (dado público, 15/12). NFSE_DOCS explícito
            # sempre prevalece sobre o padrão.
            docs=(
                os.environ.get(
                    "NFSE_DOCS", "true" if ambiente != "prod" else "false"
                )
                .strip()
                .lower()
                == "true"
            ),
        )
