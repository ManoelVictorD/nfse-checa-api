"""Configuração por variável de ambiente (segredo nunca no código).

Fail-closed de ambiente (ESP-11, 18/12/2026): só ambientes conhecidos
sobem, com apelidos canonizados. Antes só o literal ``prod`` era
reconhecido e ``NFSE_ENV=production`` subia sem ``NFSE_API_KEY`` e
com /docs ligado — agravante aqui, pois a chave é a única barreira de
abuso do lote de notas. Ambiente desconhecido é erro de configuração
e a API não sobe, em vez de cair no modo dev permissivo. /docs e
OpenAPI só nascem ligados em desenvolvimento explícito — fora de dev
ficam desligados mesmo com ``NFSE_DOCS=true``.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Apelidos aceitos por classe de ambiente, canonizados para a chave.
# Fora desta allowlist, não sobe.
_AMBIENTES: dict[str, frozenset[str]] = {
    "prod": frozenset({"prod", "production", "producao", "produção", "prd", "live"}),
    "dev": frozenset({"dev", "development", "desenvolvimento", "local"}),
    "test": frozenset({"test", "testing", "teste"}),
    "homologacao": frozenset(
        {"staging", "stage", "homolog", "homologacao", "homologação", "hml", "qa"}
    ),
}
AMBIENTES_CONHECIDOS = frozenset().union(*_AMBIENTES.values())


def _inteiro(nome: str, padrao: int, minimo: int, maximo: int) -> int:
    bruto = os.environ.get(nome, "").strip()
    if not bruto:
        return padrao
    try:
        valor = int(bruto)
    except ValueError:
        return padrao
    return max(minimo, min(maximo, valor))


def _canonizar_ambiente(bruto: str) -> str:
    normalizado = (bruto or "").strip().lower()
    for canonico, apelidos in _AMBIENTES.items():
        if normalizado in apelidos:
            return canonico
    raise RuntimeError(
        f"NFSE_ENV={bruto!r} não é um ambiente conhecido "
        f"({', '.join(sorted(AMBIENTES_CONHECIDOS))}); "
        "fail-closed: a API não sobe com ambiente não reconhecido."
    )


def _docs(ambiente: str) -> bool:
    """Docs só em dev explícito: em dev, ``NFSE_DOCS`` explícito manda
    e o padrão é ligado; fora de dev, desligado sempre. (GETs sem
    chave continuam intencionais: dado público, 15/12.)"""
    if ambiente != "dev":
        return False
    bruto = os.environ.get("NFSE_DOCS")
    if bruto is not None:
        return bruto.strip().lower() == "true"
    return True


@dataclass(frozen=True)
class Config:
    ambiente: str = "dev"
    api_key: str | None = None
    rate_limit_por_minuto: int = 60
    max_body_bytes: int = 2_097_152  # 2 MiB: lote de até 100 notas
    max_notas_lote: int = 100
    docs: bool = True

    def __post_init__(self) -> None:
        # A trava vale também para construção direta (testes, embed),
        # não só para Config.do_ambiente().
        ambiente = _canonizar_ambiente(self.ambiente)
        object.__setattr__(self, "ambiente", ambiente)
        if ambiente != "dev" and self.docs:
            object.__setattr__(self, "docs", False)
        if ambiente == "prod" and not (self.api_key or "").strip():
            raise RuntimeError(
                "NFSE_ENV de produção exige NFSE_API_KEY "
                "(fail-closed: API pública sem chave não sobe)."
            )

    @property
    def producao(self) -> bool:
        return self.ambiente == "prod"

    @classmethod
    def do_ambiente(cls) -> Config:
        ambiente = _canonizar_ambiente(os.environ.get("NFSE_ENV", "dev"))
        return cls(
            ambiente=ambiente,
            api_key=os.environ.get("NFSE_API_KEY", "").strip() or None,
            rate_limit_por_minuto=_inteiro("NFSE_RATE_LIMIT_PER_MINUTE", 60, 1, 10_000),
            max_body_bytes=_inteiro("NFSE_MAX_BODY_BYTES", 2_097_152, 1_024, 33_554_432),
            max_notas_lote=_inteiro("NFSE_MAX_NOTAS_LOTE", 100, 1, 1_000),
            docs=_docs(ambiente),
        )
