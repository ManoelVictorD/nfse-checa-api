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


def test_demo_sem_reinterpretacao_dom_codeql31():
    # Regressao CodeQL #31 (js/xss-through-dom, 2026-12-19): o XML colado
    # nao pode ser reinterpretado como HTML/DOM; parser inerte proprio e
    # exibicao so via textContent.
    js = (DEMO / "app.js").read_text(encoding="utf-8")
    for proibido in (
        "DOMParser",
        "parseFromString",
        "innerHTML",
        "outerHTML",
        "insertAdjacentHTML",
        "document.write",
    ):
        assert proibido not in js, proibido
    assert "function analisarXml" in js
    assert "textContent" in js


def test_demo_parser_inerte_roda_de_verdade():
    # Executa o app.js num contexto minimo (node) e confere os exemplos
    # ficticios + payload XSS como texto + malformados recusados.
    import shutil
    import subprocess

    node = shutil.which("node")
    assert node, "node ausente: ambiente de teste incompleto (falha alto)"
    harness = """
const fs = require('fs'); const vm = require('vm');
const code = fs.readFileSync(process.argv[1], 'utf8');
const ctx = { console, fetch: () => new Promise(() => {}),
  document: { getElementById: () => ({ value: '', textContent: '',
    addEventListener() {} }), querySelectorAll: () => [],
    querySelector: () => null,
    createElement: () => ({ appendChild() {} }) } };
vm.createContext(ctx);
vm.runInContext(code + ';globalThis.__c = checar; globalThis.__a = analisarXml;', ctx);
const dados = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const vereditos = dados.exemplos.map((e) => ctx.__c(e.xml, '2026-12-14').veredito);
const esperado = ['conforme', 'conforme_com_alertas', 'conforme_com_alertas',
  'desconforme', 'invalida'];
if (JSON.stringify(vereditos) !== JSON.stringify(esperado)) {
  throw new Error('vereditos ' + JSON.stringify(vereditos));
}
const xss = ctx.__c('<DPS versao="1.02"><infDPS><CST>' +
  '&lt;img src=x onerror=alert(1)&gt;</CST></infDPS></DPS>', '2026-12-14');
if (xss.campos.cst !== '<img src=x onerror=alert(1)>') {
  throw new Error('payload nao ficou como texto');
}
for (const mau of ['<DPS><infDPS></DPS>', '<DPS>&entidade;</DPS>',
    'texto<DPS/>', '<DPS/><DPS/>', '<DPS><CST>1</CST>']) {
  if (ctx.__a(mau) !== null) { throw new Error('aceitou malformado: ' + mau); }
}
console.log('parser-inerte-ok');
"""
    resultado = subprocess.run(
        [node, "-e", harness, str(DEMO / "app.js"), str(DEMO / "demo-data.json")],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr
    assert "parser-inerte-ok" in resultado.stdout
