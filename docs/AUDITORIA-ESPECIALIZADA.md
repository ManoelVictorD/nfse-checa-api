# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/nfse-checa-api/`).

## Onda 1 — erro corrigido em 2026-12-16

Erro: padrão repetido de IA, sem erro grosseiro na primeira tela
Correção: camada de personalidade onda 3 com motivo do domínio
Regressão: tests/design-personalidade.*

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `9cea325` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 06) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (nota de serviço) na folha de contato 06; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 10 elementos interativos, foco de teclado em BUTTON:Sem IBS/CBS (1.01), overflow 0px, erros de console 0; tablet: HTTP 200, 10 elementos interativos, foco de teclado em BUTTON:Sem IBS/CBS (1.01), overflow 0px, erros de console 0; mobile: HTTP 200, 10 elementos interativos, foco de teclado em BUTTON:Sem IBS/CBS (1.01), overflow 0px, erros de console 0. Captura pós-correção: desktop: overflow 0px, erros de console 0; tablet: overflow 0px, erros de console 0; mobile: overflow 0px, erros de console 0. |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Fechamento auditoria recorrente 04:40 — 2026-12-19 (Frente C)

HEAD base (relido ao vivo antes da correção): `d878e7a54adfab11be61028446c861a394a55b9b`.

Correção: CodeQL #31 `js/xss-through-dom` em `demo/app.js`: o XML colado não é mais reinterpretado como DOM/HTML; parser XML estrito e inerte próprio (`analisarXml`: tokeniza tags/atributos/texto, valida fechamento, só entidades predefinidas/numéricas, DTD continua recusado anti-XXE) devolve campos como strings exibidas só via `textContent`. Regressões em `tests/test_demo.py`: proibição de parser de DOM/inserção de HTML e execução real via node dos 5 exemplos, payload XSS como texto e malformados recusados.

Evidência: `pytest` completo 105/105 local nesta passada (venv isolado em /tmp com requirements do repo), incluindo `tests/test_demo.py` 5/5, sobre o HEAD base.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Sem mudança de interface neste diff; identidade própria do fechamento anterior mantida (folha de contato e `docs/DESIGN.md`). |
| AUD-02 Layout visual | PASSA | Sem mudança visual neste diff; baselines e QA visual existentes no CI sem alteração de layout. |
| AUD-03 UX/responsivo | PASSA | Fluxo do usuário inalterado; suíte do repo verde nesta passada (evidência acima). |
| AUD-04 Acessibilidade/performance | PASSA | Nenhum elemento/budget alterado; gates existentes mantidos sem enfraquecimento. |
| AUD-05 Front-end/console | PASSA | Nenhum log novo do dado corrigido; suíte verde nesta passada. |
| AUD-06 Back-end/dados/segurança | PASSA | Correção CodeQL descrita acima, sem supressão nem dispensa; regressão real na suíte. |
| AUD-07 Full stack | PASSA | Caminho completo exercitado pela suíte do repo nesta passada. |
| AUD-08 Arsenal aplicado | PASSA | Padrão seguro da classe aplicado ao código (não só documentado) e travado por teste de regressão. |
| AUD-09 Cético | PASSA | Diff conferido arquivo a arquivo contra o alerta; nenhuma supressão, nenhum gate/budget enfraquecido. |

## Fechamento CodeQL — 2026-12-19 (Frente F)

HEAD base (relido ao vivo antes da correção): `b0b67280ebe705702ccd14e8f9eb42b44f6932c5`.

Causa raiz: cobertura de linguagem do CodeQL incompleta. O código do alerta #31 (`js/xss-through-dom`, categoria `/language:javascript-typescript`) já estava corrigido (Frente C), mas o job `codeql` só analisava `languages: python`, sem `category`. A análise avançada de Python no HEAD retornava 0 resultados e JavaScript nunca era analisado; sem análise da linguagem do alerta no HEAD novo, o GitHub mantém o alerta aberto indefinidamente, mesmo sem o defeito existir.

Correção: job `codeql` em matriz `language: [python, javascript-typescript]`, `init` com `languages: ${{ matrix.language }}`, `analyze` com `category: "/language:${{ matrix.language }}"`, suíte `security-extended`, autobuild, timeout, permissões mínimas e pins por SHA inalterados. Nenhuma supressão, dispensa ou enfraquecimento de gate.

Evidência: alerta #31 relido ao vivo antes da correção (open, instância mais recente em commit antigo `62bf7be`, categoria `/language:javascript-typescript`); diff restrito a `.github/workflows/ci.yml` e docs; fechamento confirmado na mesma passada pelo CI verde no HEAD resultante e pela transição do alerta para `fixed` na API de code scanning (registro no relatório da auditoria 04:40 de 2026-12-19).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Sem mudança de interface neste diff; identidade própria mantida. |
| AUD-02 Layout visual | PASSA | Sem mudança visual; baselines e QA visual existentes intactos. |
| AUD-03 UX/responsivo | PASSA | Fluxo do usuário inalterado. |
| AUD-04 Acessibilidade/performance | PASSA | Nenhum elemento ou budget alterado; gates mantidos. |
| AUD-05 Front-end/console | PASSA | Nenhum código de front-end alterado; console-zero existente mantido. |
| AUD-06 Back-end/dados/segurança | PASSA | Cobertura CodeQL completada para as duas linguagens do repo, sem supressão. |
| AUD-07 Full stack | PASSA | CI completo no HEAD resultante exercita build, testes e SAST das duas linguagens. |
| AUD-08 Arsenal aplicado | PASSA | Regra incorporada: toda linguagem com código no repo entra na matriz CodeQL com categoria própria. |
| AUD-09 Cético | PASSA | Diff conferido arquivo a arquivo; alerta relido ao vivo; nenhum gate enfraquecido. |

## Auditoria especializada 2026-12-21 — Frente G (AUD-04/CLS)

Base auditada: HEAD `bb6c508` (relido ao vivo via API antes do commit).
Erro (AUD-04): CLS acima de 0,1 — skeleton em fluxo removido e exemplo inicial (resultados + JSON) via fetch sem reserva de altura empurravam painel/explicação.
CLS local antes (1440/768/390px): 0,130 / 0,012 / 0,000 local em demo/index.html (interceptado nas Pages: 0,130 / 0,204 / 0,197). Depois: 0,000 / 0,000 / 0,000.
Correção: carregando em overlay fixo; min-height medido em .resultados (162/187/236px) e .json (369px). Identidade preservada, nenhum conteúdo escondido.
Regressão: `tests/test_cls_aud04_2026_12_21.py`. Suíte: 108 verdes + 1 skip (pytest). Overflow horizontal 0 e console
limpo nos três tamanhos; screenshot pós-correção olhado como espectador
(evidência no workspace do programa, auditoria 2026-12-21-0530).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Identidade inalterada; só estado inicial/reserva de altura. |
| AUD-02 Layout visual | PASSA | Screenshot 1440/768/390 olhado; overflow 0, sem sobreposição/corte novo. |
| AUD-03 UX/responsivo | PASSA | Fluxo inicial idêntico nos três tamanhos, sem salto de layout. |
| AUD-04 Acessibilidade/performance | PASSA | CLS depois: 0,000 / 0,000 / 0,000 (limite 0,1), medido local com PerformanceObserver. |
| AUD-05 Front-end/console | PASSA | Console limpo nos três tamanhos na medição local. |
| AUD-06 Back-end/dados/segurança | PASSA | Sem mudança de contrato, dado ou superfície de segurança. |
| AUD-07 Full stack | PASSA | Fluxo principal exercitado na medição; suíte verde. |
| AUD-08 Arsenal aplicado | PASSA | Reserva de altura/pré-renderização do estado inicial (web.dev CLS) aplicada com medição antes/depois. |
| AUD-09 Cético | PASSA | Re-medição independente pós-correção nos três tamanhos refutando o CLS anterior: 0,000 / 0,000 / 0,000. |
