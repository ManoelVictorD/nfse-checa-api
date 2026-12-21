"""Regressão AUD-04/CLS (21/12/2026).

O skeleton de carregamento em fluxo era removido e o exemplo inicial
(resultados + JSON) entrava via fetch sem reserva de altura,
empurrando painel/explicação (CLS 0,130 em 1440px). Correção:
carregando em overlay fixo e min-height medido em .resultados/.json.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_carregando_overlay_e_reserva_de_altura():
    css = (ROOT / "demo/styles.css").read_text(encoding="utf-8")
    assert ".estado-carregando{position:fixed;inset:0" in css
    assert ".resultados{min-height:162px}" in css
    assert ".json{min-height:369px}" in css
    assert "@media (max-width:560px){.resultados{min-height:236px}" in css
