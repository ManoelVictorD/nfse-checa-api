import json
import re
from pathlib import Path

DEMO = Path(__file__).resolve().parent.parent / "demo"


def test_demo_sem_http_externo():
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    js = (DEMO / "app.js").read_text(encoding="utf-8")
    assert "http://" not in html and "http://" not in js
    assert "frame-ancestors" not in html
    assert "Content-Security-Policy" in html
    assert "console." not in js
    assert not re.search(r'<script[^>]*src="http', html)
    assert (DEMO / ".nojekyll").exists()
    assert (DEMO / ".well-known" / "security.txt").exists()
    assert (DEMO / "favicon.svg").exists()


def test_paleta_propria():
    css = (DEMO / "styles.css").read_text(encoding="utf-8").lower()
    assert "#faf6ec" in css and "#166534" in css and "#b45309" in css
    # Nem a paleta do modelo (chuvas-alerta-api) nem a proibida do programa.
    for proibida in ("#23272e", "#38bdf8", "#dc2626", "#0a1628", "#00d4b8", "#ffb020"):
        assert proibida not in css


def test_exemplos_rotulados():
    dados = json.loads((DEMO / "demo-data.json").read_text(encoding="utf-8"))
    assert dados["dados_de_exemplo"] is True
    assert len(dados["exemplos"]) == 5
    assert all(e["dados_de_exemplo"] for e in dados["exemplos"])
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    assert "fictícios" in html and "01/01/2027" in html
