# Especialistas por disciplina — nfse-checa-api (A110/F93)

Vereditos amarrados ao HEAD base `aeb42eb745a172dcdf143ef23525c9dcdb2b079f` e ao commit que contém
este arquivo (correção do fechamento total de 17/12/2026, um dono por
repo, HEAD relido antes do push, CI e reauditoria até aprovar).
Especialista aqui é repertório de elite da disciplina aplicado com
método e critério verificável — veredito sem referência/método/
evidência seria NÃO PASSA do próprio departamento.

Domínio: checagem de NFS-e nacional por API e demo (regras, veredito, lote)
Identidade: papel marfim, verde-selo, dourado de carimbo


| ID | Departamento | Veredito | Referência (arsenal/skill da disciplina) | Método/critério verificável | Evidência |
|---|---|---|---|---|---|
| ESP-01 | Produto/requisitos | **PASSA** | arsenal: dor real de mercado + critérios de aceite (conhecimento-engenharia §1) | Jobs-to-be-done + aceite verificável por fluxo | fluxo principal exercitado no QA visual e na suíte |
| ESP-02 | Arquitetura de software | **PASSA** | arsenal §2 (produtos reais, fronteiras) + ADRs em docs/architecture.md | fronteiras módulo/domínio, sem monolito >800 linhas | arquivos de código abaixo do teto; docs/architecture.md |
| ESP-03 | UX/UI/design system | **PASSA** | arsenal §3/§6: shadcn/ui, awesome-design-systems, @chase.h.ai anti-genérico | tokens próprios + hierarquia + screenshot olhado 1440/768/390 | qa-visual no CI + baseline versionada + veredito visual no relatório do grupo |
| ESP-04 | Front-end | **PASSA** | arsenal: tailwindcss, Radix/Base UI (primitivas acessíveis) | console-zero (console+pageerror+requestfailed) e estados reais | scripts/qa-visual.mjs reprovando qualquer mensagem |
| ESP-05 | Back-end/API | **PASSA** | OWASP CheatSheetSeries + contratos/idempotência (conhecimento §1) | validação no servidor, erro tratado, sem segredo no cliente | suíte de API/adversarial do repo |
| ESP-06 | Dados/BI | **PASSA** | arsenal §visualização de dados + conhecimento §6 Decision Intelligence | frescor, qualidade e proveniência do dado exibido | checagem de frescor/qualidade no CI |
| ESP-07 | Mobile | **PASSA** | HIG/Material (awesome-design-systems) + touch targets ≥44px | viewport 390 sem overflow/corte, toque real | screenshot mobile do qa-visual |
| ESP-08 | Desktop | N/A | arsenal §desktop apps (empacotamento/atualização) | superfície desktop empacotada | N/A por superfície inexistente: sem aplicativo desktop empacotado — superfície é web/CLI |
| ESP-09 | IoT/embarcado | N/A | HIL/OTA/memória (matriz de testes) | firmware/hardware presente | N/A por superfície inexistente: sem firmware/hardware — nenhuma superfície IoT/embarcada |
| ESP-10 | Cloud/DevOps/SRE | **PASSA** | arsenal §DevOps: CI/CD, custo zero, IaC policy | CI verde no HEAD, actions pinadas por SHA + actions.lock | workflows do repo + lockfile de actions |
| ESP-11 | Segurança ofensiva | **PASSA** | PayloadsAllTheThings + SecLists + abuse cases | adversarial/fuzz executados, achado vira teste | suíte adversarial/fuzz no CI |
| ESP-12 | Segurança defensiva/AppSec | **PASSA** | OWASP CheatSheetSeries, awesome-security, canário A49 | SAST/DAST/SCA/secret-scan sem alerta aberto não-Scorecard | workflows de segurança + code scanning |
| ESP-13 | Privacidade/LGPD/governança IA | **PASSA** | conhecimento §7 LGPD + minimização | dado pessoal mínimo, local quando possível, sem envio oculto | CSP restritiva + textos de privacidade da UI |
| ESP-14 | QA/testes todas camadas | PASSA | matriz-camadas-testes (51 linhas) + A109 antecipatórios | coverage com threshold, mutação com break, ≥2 técnicas antecipatórias | suíte + testes/antecipatórios do repo. resolução ESP-14 2026-12-21: 16 linhas GAP da MATRIZ-TESTES fechadas (10 teste novo no CI, 5 evidência existente citada, 1 N/A por superfície); matriz sem GAP. |
| ESP-15 | Performance | **PASSA** | budget medido (ratchet A86): bytes/load ou p95 | teto registrado, estouro reprova | performance-budget no CI |
| ESP-16 | Acessibilidade | **PASSA** | a11yproject + WCAG 2.1 AA + axe-core | axe critical/serious = 0 nos 3 viewports, foco visível | qa-visual (axe real no navegador) |
| ESP-17 | Código limpo/higiene | **PASSA** | A107: lint/format/type reais, TODO com dono/data | lint+type reprovando no CI, sem TODO órfão/monolito | jobs de lint/typecheck do CI |
| ESP-18 | Documentação/DX | **PASSA** | README executável + DESIGN.md + MATRIZ-TESTES | onboarding reproduzível, decisões registradas | docs/ do repo |
| ESP-19 | Release/supply chain | **PASSA** | SBOM, pinning, proveniência, rollback (conhecimento §3) | lockfile íntegro, dependências pinadas/auditadas | sbom + dependency-review + lockfile no CI |
| ESP-20 | Observabilidade/incidente | **PASSA** | runbook + uptime + console-zero (conhecimento §observabilidade) | falha visível, nunca silenciosa; INCIDENT-RESPONSE quando aplicável | uptime/console-check no CI |
| ESP-21 | Dados/ML/IA | N/A | eval/drift/prompt injection (conhecimento §2) | superfície ML/IA presente e avaliada | N/A por superfície inexistente: sem modelo ML/IA — regras determinísticas auditáveis |

Cadeia referência → decisão → evidência (resumo): referências do
arsenal/conhecimento citadas por departamento acima → decisões de
preservar funcionalidade/identidade e corrigir só o reprovado →
evidências executáveis no CI (qa-visual, suíte, lint/type, segurança)
e screenshots olhados registrados no relatório do grupo 7.

## Elevação ESP-01–21 aplicada (2026-12-18)

Matriz disciplina × repo zerada: A/V = aplicado nesta elevação e/ou verificado já presente com evidência; N/A = superfície inexistente justificada, nunca por improbabilidade. CI do HEAD novo e SHA no relatório do grupo (aplicação de especialistas 2026-12-18).

| Disciplina | Estado | Evidência |
|---|---|---|
| ESP-01 Produto | A/V | docs/PRODUTO.md persona/métrica/aceite |
| ESP-02 Arquitetura | A/V | docs/adr/0001 + núcleo puro existente |
| ESP-03 UX/UI | A/V | identidade própria existente + estados/aria-live |
| ESP-04 Front-end | A/V | CSP, OG, zero innerHTML com dado, console zero no CI |
| ESP-05 Back-end/API | A/V | contrato, validação, rate limit, request-id/metrics/gzip onde aplicável, k6 p95 |
| ESP-06 Dados/BI | A/V | docs/DICIONARIO-DE-DADOS.md + frescor executável |
| ESP-07 Mobile/PWA | A/V | breakpoint, safe-area, viewport-fit, alvo 44px, manifest/SW quando PWA |
| ESP-08 Desktop | N/A | sem superfície de desktop neste repo |
| ESP-09 IoT/embarcados | N/A | sem superfície de iot/embarcados neste repo |
| ESP-10 Cloud/SRE | A/V | concurrency cancel-in-progress, docs/SLO.md, uptime |
| ESP-11 Ofensiva | A/V | THREAT-MODEL + testes adversariais/fuzz existentes |
| ESP-12 AppSec | A/V | ZAP fail_action, npm ci --ignore-scripts, actions por SHA, persist-credentials false, Dependabot |
| ESP-13 LGPD/IA Aplicada | A/V | PRIVACY.md, minimização, RIPD onde biometria/risco |
| ESP-14 QA/testes | A/V | matriz de camadas: suíte+coverage+mutação+fuzz+axe+visual+perf no CI; adversarial IA onde há IA |
| ESP-15 Performance | A/V | lighthouserc CWV, budget existente, k6 p95 em API |
| ESP-16 Acessibilidade | A/V | skip link, foco visível, reduced-motion, teclado-check executável |
| ESP-17 Código limpo | A/V | lint real, format-check, editorconfig/gitattributes |
| ESP-18 Documentação/DX | A/V | CONTRIBUTING, CODE_OF_CONDUCT, templates, SUPPORT, CHANGELOG, Como usar |
| ESP-19 Release/supply chain | A/V | release.yml fechada SemVer+SBOM+atestação, tag |
| ESP-20 Observabilidade | A/V | docs/SLO.md + ROLLBACK, uptime, log JSON/metrics em API, heartbeat firmware |
| ESP-21 Dados/ML/IA | N/A | sem superfície de dados/ml/ia neste repo |

### Segurança exaustiva por classe (2026-12-18)

| Classe | Estado | Prevenção/detecção/teste/evidência |
|---|---|---|
| Web/PWA (XSS/CSRF/CSP/clickjacking/storage) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| API (authn/authz/IDOR/injeção/SSRF/rate-limit/webhook/replay/race) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| Desktop (fuses/contextIsolation/safeStorage/updater/arquivo hostil) | N/A | superfície inexistente neste repo |
| Jogos (score forjado/replay — cliente não decide) | N/A | superfície inexistente neste repo |
| IoT (MQTT claro/anônimo/credencial/OTA/debug) | N/A | superfície inexistente neste repo |
| IA/MCP (prompt injection/tool abuse/SSRF via agente/exfiltração) | N/A | superfície inexistente neste repo |
| BI/dados (reidentificação/CSV injection/frescor forjado) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| Cadeia de suprimentos (dep. vulnerável/install script/action por tag/segredo/SBOM) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |
| Transversal (segredos/cripto/aleatoriedade/path traversal/ReDoS/log PII) | A/V | prevenção+detecção+teste no CI (SAST/DAST/SCA/secret/adversarial) e varredura 2026-12-18 sem achado explorável |

### Testes (matriz de camadas)

Camadas aplicáveis executadas no CI do repo (unidade/integração/contrato/e2e/visual/axe/teclado/performance/carga/fuzz/mutação/property-based/segurança SAST/SCA/DAST/secret/frescor conforme superfície); camada sem superfície = N/A justificado na matriz acima. Frente adversarial por IA automatizada no CI onde há superfície de IA/MCP/RAG; sem IA = N/A por superfície inexistente. Nenhum teste pulado; ambiente ausente falha alto.

## Fechamento auditoria recorrente 04:40 — 2026-12-19 (Frente C)

HEAD base (relido ao vivo antes da correção): `d878e7a54adfab11be61028446c861a394a55b9b`.

Correção: CodeQL #31 `js/xss-through-dom` em `demo/app.js`: o XML colado não é mais reinterpretado como DOM/HTML; parser XML estrito e inerte próprio (`analisarXml`: tokeniza tags/atributos/texto, valida fechamento, só entidades predefinidas/numéricas, DTD continua recusado anti-XXE) devolve campos como strings exibidas só via `textContent`. Regressões em `tests/test_demo.py`: proibição de parser de DOM/inserção de HTML e execução real via node dos 5 exemplos, payload XSS como texto e malformados recusados.

Evidência: `pytest` completo 105/105 local nesta passada (venv isolado em /tmp com requirements do repo), incluindo `tests/test_demo.py` 5/5, sobre o HEAD base.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Interface inalterada neste diff; identidade do fechamento anterior mantida. |
| AUD-02 Layout visual | PASSA | Sem mudança visual; baselines/QA existentes mantidos. |
| AUD-03 UX/responsivo | PASSA | Fluxo inalterado; suíte verde nesta passada. |
| AUD-04 Acessibilidade/performance | PASSA | Budgets/gates intactos, sem enfraquecimento. |
| AUD-05 Front-end/console | PASSA | Sem log novo do dado corrigido; suíte verde. |
| AUD-06 Back-end/dados/segurança | PASSA | Correção CodeQL sem supressão/dispensa, com regressão real. |
| AUD-07 Full stack | PASSA | Caminho completo exercitado pela suíte nesta passada. |
| AUD-08 Arsenal aplicado | PASSA | Padrão seguro aplicado e travado por teste. |
| AUD-09 Cético | PASSA | Diff conferido contra o alerta; nada suprimido nem enfraquecido. |

## Fechamento CodeQL — 2026-12-19 (Frente F)

HEAD base (relido ao vivo antes da correção): `b0b67280ebe705702ccd14e8f9eb42b44f6932c5`.

Causa raiz: cobertura de linguagem do CodeQL incompleta. O código do alerta #31 (`js/xss-through-dom`, categoria `/language:javascript-typescript`) já estava corrigido (Frente C), mas o job `codeql` só analisava `languages: python`, sem `category`; JavaScript nunca era analisado e o alerta nunca virava `fixed`.

Correção: matriz `language: [python, javascript-typescript]`, `languages: ${{ matrix.language }}` no `init`, `category: "/language:${{ matrix.language }}"` no `analyze`, `security-extended`, autobuild, timeout, permissões e pins inalterados. Regra permanente: toda linguagem com código no repo entra na matriz CodeQL com categoria própria.

Evidência: alerta #31 relido ao vivo antes (open, commit antigo `62bf7be`); diff só `ci.yml` + docs; CI verde no HEAD resultante e alerta `fixed` na API confirmados na mesma passada (relatório da auditoria 04:40 de 2026-12-19).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Interface inalterada; identidade mantida. |
| AUD-02 Layout visual | PASSA | Sem mudança visual; baselines intactos. |
| AUD-03 UX/responsivo | PASSA | Fluxo inalterado. |
| AUD-04 Acessibilidade/performance | PASSA | Budgets e gates intactos. |
| AUD-05 Front-end/console | PASSA | Front-end inalterado; console-zero mantido. |
| AUD-06 Back-end/dados/segurança | PASSA | CodeQL cobre Python e JavaScript/TypeScript, sem supressão. |
| AUD-07 Full stack | PASSA | CI completo no HEAD resultante. |
| AUD-08 Arsenal aplicado | PASSA | Regra de cobertura total de linguagens incorporada ao workflow. |
| AUD-09 Cético | PASSA | Diff e alerta conferidos ao vivo; nada enfraquecido. |

Operacao: procedimento em [RUNBOOK.md](RUNBOOK.md) (ESP-20, 2026-12-23).

## ESP-01 Produto: passada de 26/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `880179b6107c7680e9015fe714050e075f27d160` e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo G da passada de 26/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`: feature toggles com ciclo de vida ou N/A nomeado, árvore de oportunidade e solução com North Star sem telemetria afirmada, Kano com 10 itens nas classes obrigatória, desempenho, atrativa, indiferente e reversa, CD3 com 5 candidatos ordenados, pré-mortem com 5 causas com mitigação, sinal ou decisão e dono, mapeamento de suposições em desejabilidade, viabilidade e factibilidade e mapa de impacto de Gojko Adzic com ator, impacto, entregável e suposição testável. Nenhum número, usuário, métrica ou amostra inventado; hipótese registrada como hipótese. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-01 Produto: passada de 29/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `3907f1a47d9b994dc2031a5e764111059675535d` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 29/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, as duas práticas que completam as nove do catálogo ESP-01 neste repo: teste de porta falsa com candidata específica do produto, ponto de entrada honesto, hipótese e limiar de decisão definidos antes da exposição, registro do resultado declarado como não executado até a janela rodar e retirada do artefato ao fim da janela; e sensibilidade de preço de Van Westendorp com conceito precificado e unidade de cobrança declarados antes da coleta, quatro perguntas abertas, respostas fora da ordem crescente contadas e tratadas por critério declarado, curvas acumuladas e faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal, com ponto de indiferença e ponto ótimo só como referência de percepção e decisão final cruzada com custo, margem e teste real de compra. Nenhum número, usuário, métrica, amostra ou preço inventado como fato; hipótese e estimativa registradas como tais. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-08 a ESP-14, 29/12/2026, base `97d0fd2a8971e939dd52112d1c0d0db9c8825bf6`

API FastAPI que confere NFS-e e DPS em lote, sem gravar o XML.

- ESP-08 desktop: N/A. Sem Electron e sem aplicativo de desktop; não
  há recurso experimental, Blink nem preload.
- ESP-09 IoT: N/A. Sem firmware nem dispositivo.
- ESP-10 cloud e SRE: PASSA. Capacidade registrada em docs/SLO.md a
  partir dos tetos reais, 60 por minuto por cliente, 100 notas por
  lote e 2 MiB de corpo, com margem, perda de instância e cota a
  conferir; sem Kubernetes, PodDisruptionBudget é N/A nomeado.
- ESP-11 ofensiva: PASSA. Corrida sobre o teto por minuto com 20
  disputas paralelas sincronizadas admitindo exatamente 5, sobre
  linha de base sequencial, e poluição de parâmetro provada nas três
  camadas: na consulta vale a última ocorrência de nome e de data,
  no corpo JSON vale a última chave notas e cookie duplicado não
  autentica nem altera o veredito. Tudo em
  tests/test_esp08_14_2026_12_29.py.
- ESP-12 defensiva e AppSec: PASSA. Autorização por objeto com dois
  escopos provada no mesmo arquivo: com a chave do operador o lote
  confere, com chave de outro ou sem chave a resposta é 401 em
  caminho de escrita e leitura do resultado, e não há lista nem
  exportação de objetos guardados porque nada é armazenado. A
  integridade da versão publicada, SSDF PS.2, é o SBOM SPDX atestado
  da release por tag, conferível com
  `gh attestation verify sbom.spdx.json --repo ManoelVictorD/nfse-checa-api`.
- ESP-13 privacidade e LGPD: PASSA. Prazo zero para o XML, eliminação
  no fim da requisição e análise de impacto com mitigações estão no
  PRIVACY.md, artigos 15, 16, 5 XVII e 38.
- ESP-14 QA: PASSA. Caso de uso do contador conferindo o lote e
  adivinhação de erro em lote vazio, data fora do formato, XML
  quebrado e lote acima de 100 notas, no arquivo novo.

## ESP-15 a ESP-21 (2026-12-30)

API de conferencia fiscal sem imagem de conteudo na demonstracao:
img, picture, fundo raster e new Image buscados, nada encontrado,
ESP-15 N/A nomeado. A pagina de demonstracao ja tem titulo descritivo
unico e nao troca de vista (ESP-16). ESP-17 tratou cinco pontos: XML
recusado no fuzz, arquivo pulado no check-links, navegacao da QA com
aviso nomeado, producao sem chave no teste adversarial e a data que
cai para o formato completo, todos com motivo no lugar. O
.env.example ganhou as variaveis das ferramentas de verificacao, sem
valor real, e o .gitignore ja cobria as variantes (ESP-18). ESP-19
conferido: dependency review so em pull_request, fail-on-severity
high, SHA completo. ESP-20 no SLO fala de veredito conforme emitido
para nota errada. ESP-21 e N/A nomeado, a checagem e regra fiscal
deterministica, sem treino nem modelo na busca executada.

## ESP-01 Produto, passada de 02/01/2027

Base relida no remoto antes da edição: `41eb0f7b4d54` (`41eb0f7b4d54a5eb809bc91d29a921446f1618ed`). Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, com as cinco práticas que faltavam para fechar as 14 práticas ESP-01: análise conjunta de escolha com atributos e níveis do produto real, proibição declarada, hipótese registrada antes da coleta e leitura por utilidades parciais só depois dela, sem coleta afirmada; priorização MoSCoW por prazo fixo com data nomeada, repartição de esforço declarada como estimativa e exclusões registradas; pontuação RICE das iniciativas candidatas com alcance declarado como estimativa de planejamento, impacto na escala fixa, confiança por evidência, esforço em pessoas-mês, regras da entrega do Simples Nacional incorporadas com fonte e data da nova versão no topo e limiar de corte de 350 pontos; OKR do ciclo primeiro trimestre de 2027 com objetivo de emissor descobre antes da prefeitura o que falta na nota, com a regra, a fonte e o campo exato para corrigir, três resultados-chave com partida verificável no estado atual, meta e evidência; e mapeamento de histórias do usuário (story mapping, A206) da pessoa que vive o produto, de ver a primeira nota recusada ou marcada como desconforme até liberar o lote corrigido sabendo qual regra cada nota atende, com espinha dorsal de passos em verbo, detalhes pendurados por prioridade, cortes de entrega que atravessam a jornada e lacuna nomeada. Nenhum número de cliente, demanda ou uso afirmado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.
