# nfse-checa-api ✓

API livre que **confere NFS-e/DPS em lote nos dois leiautes** — o 1.01, em
transição, e o **1.02 da Nota Técnica nº 009** — e aponta, nota a nota, o
que falta de **IBS/CBS** (CST, cClassTrib, cIndOp, grupo `gIBSCBS`), do
**Simples Nacional** e de **locação/condomínio**, com **fonte e data** de
cada regra. Para contador e desenvolvedor de emissor/ERP que não pode
conferir nota a nota na mão.

> ⚠️ **A dor, com data:** a NFS-e nacional mudou de leiaute em
> **07–08/12/2026** (NT 009, leiaute 1.02, releases 1–3 em produção;
> release 4, do Simples, prevista para **24/12/2026**). Nota sem os campos
> de IBS/CBS não é recusada até 31/12/2026, mas já é tratada como
> **desconformidade** — e a adequação dos sistemas vence em
> **01/01/2027**. Esta API mostra hoje o que vai barrar em janeiro.

**Demonstração:** https://manoelvictord.github.io/nfse-checa-api/
(checador no navegador: cole um XML ou use os exemplos fictícios — nada
sai da página)

## Captura de tela

![Captura de tela da interface do projeto](tests/visual/baseline-desktop.png)

## Endpoints

| Método e rota | O que faz |
|---|---|
| `POST /v1/checar` | Lote JSON `{notas: [{nome, xml}], data_referencia}` (até 100 notas) → veredito por nota + resumo |
| `POST /v1/checar/xml` | Uma nota em XML cru (`application/xml`) |
| `GET /v1/regras` | Catálogo das 20 regras, cada uma com fonte e data |
| `GET /v1/exemplos` | 5 XMLs fictícios rotulados (conforme, sem IBS/CBS, Simples, isento, XXE) |
| `GET /openapi.json` · `GET /docs` · `GET /health` | OpenAPI, Swagger UI, saúde |

Vereditos: `conforme`, `conforme_com_alertas`, `desconforme`, `invalida`.
A `data_referencia` muda a severidade: sem IBS/CBS é alerta
(desconformidade) em dezembro/2026 e erro a partir de 01/01/2027.

Exemplo de resposta (resumida):

```json
{
  "data_referencia": "2026-12-14",
  "resumo": {"total": 2, "por_veredito": {"conforme": 1, "conforme_com_alertas": 1},
             "por_leiaute": {"1.01": 1, "1.02": 1}},
  "resultados": [{"nome": "b.xml", "veredito": "conforme_com_alertas",
    "achados": [{"regra": "NFSE001", "severidade": "alerta",
                 "campo": "gIBSCBS/CST/cClassTrib",
                 "corrigir": "Emitir no leiaute 1.02 com CST, cClassTrib, cIndOp e o grupo gIBSCBS."}]}]
}
```

## O que é conferido

- **Leiaute detectado** (declarado no atributo `versao` ou inferido pelos
  campos de IBS/CBS — a origem é declarada na resposta).
- **IBS/CBS:** presença do grupo, CST, cClassTrib, cIndOp, formatos,
  valores `vIBS`/`vCBS`, `verCalcIBSCBS` — e o caso inverso: CST 400
  (isenção), 410 (imunidade/não incidência) ou 820 (documento específico)
  **não** deve trazer o grupo; se trouxer, é erro (recusa na NT 009).
- **Simples Nacional:** optante (`opSimpNac` 2, 3 ou 4) sem
  `regApIBSCBSSN`/`cAtvSN`, e faixas válidas desses campos.
- **Locação/condomínio:** fato gerador novo (ex.: 99.02 a 99.05) sem o
  grupo correspondente, ou grupo vazio.
- **Identificação e valores:** chave/Id (série alfanumérica aceita),
  CNPJ/CPF do prestador com dígito verificador, valor do serviço, datas,
  código IBGE do município, duplicidade de chave no lote.

## Leitura segura de XML

O XML é de terceiros, então é tratado como hostil: teto de 256 KiB por
nota e de bytes do corpo (vale também para corpo *chunked*), recusa de
DTD/entidades (**anti-XXE e anti-"billion laughs"**) antes do parsing,
parser `defusedxml` com `forbid_dtd`/`forbid_entities`/`forbid_external`,
tetos de elementos/profundidade/texto e recusa de XInclude. Nada do XML
enviado é gravado ou logado.

## Limite honesto

Isto é **conferência de presença e coerência dos campos**, não a
validação oficial de schema (XSD) nem as regras de negócio completas da
Sefin Nacional/ADN. Nota `conforme` aqui ainda pode ser recusada lá por
regra fora deste catálogo — a resposta da API diz isso em toda chamada.
Os XMLs de exemplo são **fictícios e ilustrativos** (não são XML oficial
de emissão).

## Como rodar

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m nfse_checa exemplos          # vereditos dos exemplos
PYTHONPATH=src python -m nfse_checa checar nota.xml   # conferir arquivos
PYTHONPATH=src python -m nfse_checa regras            # catálogo com fonte e data
PYTHONPATH=src python -m nfse_checa servidor          # API em 127.0.0.1:8000
# ou com Docker:
NFSE_API_KEY=uma-chave-forte docker compose up --build
```

Configuração por ambiente (ver `.env.example`): `NFSE_ENV` (allowlist
fail-closed: `dev`/`development`/`local`, `test`/`teste`,
`staging`/`homologacao`/`hml`/`qa` e produção como
`prod`/`production`/`producao`/`prd`/`live`; valor desconhecido não
sobe e /docs só nasce ligado em dev), `NFSE_API_KEY`
(obrigatória em qualquer apelido de produção — fail-closed; quando definida, os POSTs
exigem o header `X-API-Key`), `NFSE_RATE_LIMIT_PER_MINUTE`,
`NFSE_MAX_BODY_BYTES`, `NFSE_MAX_NOTAS_LOTE`, `NFSE_DOCS`.

## Arquitetura

```
src/nfse_checa/
  app.py              API FastAPI (corpo em fluxo com teto, rate limit, headers, OpenAPI)
  cli.py              CLI (checar, exemplos, regras, servidor)
  config.py           ambiente (fail-closed em prod)
  core/xmlseguro.py   leitura segura de XML (anti-XXE/billion laughs, tetos)
  core/regras.py      catálogo das 20 regras com fonte e data
  core/checa.py       motor: extração, conferência, lote e resumo
  core/exemplos.py    5 XMLs fictícios rotulados
data/exemplos.json    os mesmos exemplos, versionados
demo/                 checador estático (GitHub Pages, console silencioso)
```

Detalhes em [docs/architecture.md](docs/architecture.md),
[THREAT-MODEL.md](THREAT-MODEL.md) e [SECURITY.md](SECURITY.md).

## Testes e CI

Testes de leitura segura de XML (XXE, billion laughs, profundidade,
XInclude), motor de conferência (cada regra), API, CLI, demo e entrada
hostil + fuzzing do parser (Atheris). CI bloqueante: testes, ruff,
pip-audit, Gitleaks, TruffleHog, Semgrep, CodeQL (security-extended),
Trivy (fs + imagem), ZAP no site, Scorecard, Socket.dev,
dependency-review, pre-commit, console silencioso (A39) e uptime horário.
Actions fixadas por SHA com `actions.lock` (transitivas incluídas).

## Fontes (consultadas em 14/12/2026)

- Nota Técnica SE/CGNFS-e nº 009, versão 1.02 — Ato Técnico Conjunto
  nº 13, publicado em 02/12/2026; releases 1–3 em produção em
  07–08/12/2026, release 4 (Simples Nacional) prevista para 24/12/2026;
  adequação recomendada até 01/01/2027. Resumo técnico consultado:
  https://pegaxml.com.br/notas-tecnicas/nfse-nt-009-leiaute-ibs-cbs
- NT 009 explicada (leiaute, Simples, locação, chave com série):
  https://nfe.io/docs/legislacao/nt-009-nfse-nacional/ e
  https://www.totvs.com/blog/fiscal-clientes/nfs-e-nacional-nt-009-v-1-02-atualiza-leiaute-e-regras-de-emissao/
- Análise de mercado do programa (12/12/2026): dor, prazos e a ausência de
  API livre em lote nos dois leiautes.

## Licença

MIT — ver [LICENSE](LICENSE). Projeto independente, sem vínculo com a
Receita Federal, o Comitê Gestor da NFS-e ou a Sefin Nacional.


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).


Canário de detecção (baseline A49): https://canarytokens.com/tags/feedback/s47btc0xxbx1uaafvqasud8jm/index.html — URL única deste repositório; se acessada, dispara alerta ao mantenedor. Nunca acessar para testar.

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
