# performance budget: p95 do motor com thresholds que reprovam (A86).
"""Snapshot + performance + frescor (elevação onda 3, 16/12/2026)."""

import json
import time
from datetime import date
from pathlib import Path

from nfse_checa.core.checa import checar_xml
from nfse_checa.core.exemplos import EXEMPLOS

ROOT = Path(__file__).resolve().parent.parent


def test_snapshot_vereditos_exemplos():
    esperado = json.loads(
        (ROOT / "tests" / "snapshots" / "vereditos.json").read_text(encoding="utf-8")
    )
    atual = (
        {
            nome: checar_xml(xml, nome=nome, referencia=date(2026, 12, 16))["veredito"]
            for nome, xml in EXEMPLOS.items()
        }
        if isinstance(EXEMPLOS, dict)
        else {
            ex["nome"]: checar_xml(ex["xml"], nome=ex["nome"], referencia=date(2026, 12, 16))[
                "veredito"
            ]
            for ex in EXEMPLOS
        }
    )
    assert atual == esperado


def test_performance_motor_p95():
    xml = next(iter(EXEMPLOS.values())) if isinstance(EXEMPLOS, dict) else EXEMPLOS[0]["xml"]
    tempos = []
    for _ in range(50):
        t0 = time.perf_counter()
        checar_xml(xml, referencia=date(2026, 12, 16))
        tempos.append((time.perf_counter() - t0) * 1000)
    tempos.sort()
    assert tempos[int(len(tempos) * 0.95) - 1] < 1000, f"p95 {tempos[-1]:.1f}ms acima do orçamento"


def test_frescor_dentro_da_validade():
    from datetime import timedelta

    meta = json.loads((ROOT / "data" / "frescor.json").read_text(encoding="utf-8"))
    vence = date.fromisoformat(meta["atualizado_em"]) + timedelta(days=meta["validade_dias"])
    assert date.today() <= vence, f"dados vencidos em {vence}: revisar a fonte"
