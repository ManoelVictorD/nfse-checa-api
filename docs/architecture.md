# Arquitetura — nfse-checa-api

## Fluxo de conferência
1. `app.py` lê o corpo em fluxo com teto de bytes (vale para *chunked*),
   aplica rate limit, chave de API (quando configurada) e headers.
2. `core/xmlseguro.py` recusa DTD/entidades/XInclude e estruturas
   abusivas antes e durante o parsing (`defusedxml`).
3. `core/checa.py` extrai os campos por nome local (qualquer
   namespace/posição), detecta o leiaute e aplica o catálogo de
   `core/regras.py`; cada achado cita regra, fonte e data.
4. O lote volta com veredito por nota, resumo (vereditos, leiautes,
   principais faltas) e o aviso de limite (não substitui o XSD oficial).

## Por que busca por nome local
Emissores organizam o XML de jeitos diferentes e o leiaute muda entre
1.01 e 1.02. Procurar `CST`, `cClassTrib`, `gIBSCBS` etc. em qualquer
posição torna a conferência útil nos dois leiautes sem fingir que é o
validador oficial de schema — o limite é declarado em toda resposta.

## Demo
`demo/` é estática (Pages): o checador roda a lógica essencial no
navegador sobre o XML colado ou os exemplos fictícios de
`demo-data.json`, sem rede externa e com console silencioso verificado em
CI (A39). Nenhum XML sai da página do visitante.
