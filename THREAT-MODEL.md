# Threat Model — nfse-checa-api

## Ativos
- A máquina de quem hospeda (o XML enviado não pode ler arquivo nem rede).
- A integridade do veredito (nota desconforme não pode sair "conforme"
  por truque de XML; exemplo fictício nunca passa por nota real).
- O conteúdo fiscal enviado (CNPJ, valores): não é gravado nem logado.
- A disponibilidade da API (lote grande não pode derrubar o serviço).

## Ameaças e controles
| Ameaça | Probabilidade/impacto | Controle | Teste/evidência |
|---|---|---|---|
| XXE (entidade externa lê arquivo/rede) | média / alto | Recusa de `<!DOCTYPE`/`<!ENTITY` antes do parse + `defusedxml` (`forbid_dtd`, `forbid_entities`, `forbid_external`) | `test_xxe_recusado`, exemplo `ataque-xxe.xml` |
| Billion laughs (expansão exponencial) | média / alto | Idem: sem DTD não há entidade para expandir; teto de bytes por nota | `test_billion_laughs_recusado` |
| XInclude / `xml-stylesheet` / PI estranha | baixa / médio | Recusa explícita na varredura e pós-parse | `test_xinclude_recusado`, `test_xml_stylesheet_recusado` |
| XML gigante / profundo / com elementos demais (DoS) | alta / médio | Tetos: 256 KiB/nota, corpo em fluxo com teto (vale p/ *chunked*), 10 mil elementos, profundidade 64, texto/atributos limitados | `test_grande_demais_recusado`, `test_profundidade_recusada`, `test_corpo_grande_413` |
| Lote abusivo (notas demais) | média / médio | Teto de notas por lote (100) + rate limit por IP | `test_lote_acima_do_teto_422`, `test_rate_limit_429` |
| Namespace/posição usados para esconder campo | média / médio | Busca por nome local em qualquer posição/namespace; leiaute inferido declarado | `test_leiaute_inferido_por_campos` |
| Veredito "conforme" lido como garantia oficial | alta / médio | Aviso em toda resposta: não substitui XSD/regras da Sefin; fonte e data por achado | `test_regras_com_fonte_e_data`, README |
| Vazamento do XML enviado (log/disco) | baixa / alto | Nada gravado/logado; erro genérico sem eco do conteúdo; demo 100% no navegador | revisão de código; `test_entrada_hostil_nao_quebra` |
| XSS na demo via XML colado | média / médio | Saída só com `textContent`, CSP `default-src 'self'`, sem recursos externos, frame-buster, console silencioso (A39) | `test_demo_sem_http_externo`, console-check em CI |
| Chave de API ausente em produção | baixa / alto | Fail-closed: `NFSE_ENV=prod` sem `NFSE_API_KEY` não sobe; comparação em tempo constante | `test_prod_sem_chave_nao_sobe`, `test_chave_exigida_quando_configurada` |
| Supply chain (dependência/Action comprometida) | baixa / alto | Deps fixadas, pip-audit/Trivy/Socket, Actions por SHA + `actions.lock`, Gitleaks/TruffleHog | CI bloqueante |
| Regra desatualizada (NT nova muda o leiaute) | alta / médio | Catálogo versionado com fonte/data (`GET /v1/regras`); regra nova entra com teste | catálogo em `core/regras.py` |

Superfícies inexistentes (N/A justificado): sem banco de dados, sem
upload de arquivo compactado (nenhuma descompactação), sem autenticação de
usuário final, sem pagamento, sem IA/LLM, sem webhook de saída — logo sem
SSRF, sem SQLi e sem prompt injection nesta versão.

## Fora de escopo
- Validação oficial de schema (XSD) e regras de negócio completas da
  Sefin Nacional/ADN: quem decide a recusa é a Sefin.
- Emissão, cancelamento ou consulta de NFS-e: esta API só audita o XML
  que já existe.
- Persistência de lotes/relatórios: a resposta é o relatório.

## Resposta a incidente
Revogar `NFSE_API_KEY`, publicar correção com changelog e avisar pelo
SECURITY.md (PVR/e-mail).

## Canary token (A49)
Plantado neste repositório (URL única abaixo e no README); ressalva
obsoleta removida em 15/12/2026. Nunca acessar para testar.

## Cobertura por catálogo (A57–A64) — auditoria quíntupla 14/12/2026

Catálogo canônico de 40 ameaças (`catalogo-ameacas-prevencoes.md`): OWASP
Top10 2025/ASVS 5/API 2023/LLM 2026/Agentic 2026, MITRE ATT&CK/ATLAS, CWE
Top25, SSDF, SLSA, KEV. Cobertura declarada por catálogo e superfície,
nunca absoluta. ASVS por risco (A58); LLM/MCP onde houver IA (A59);
KEV∩inventário diário (A60 — 14/12/2026: KEV 2026.12.11 × alertas = 0);
SLSA sem release binária = N/A registrado (A61); humano com callback em
número conhecido e dupla aprovação, voz/vídeo não autenticam (A63);
resposta exercitada com tabletop registrado (A64, ver INCIDENT-RESPONSE).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 4 | Injection | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 5 | XSS | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 6 | SSRF | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 7 | Auth quebrada/credential stuffing | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 11 | Desserialização/upload/path traversal | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 12 | XXE/zip-slip | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 13 | Rate limit/custo/DoS | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 14 | Prompt injection | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 23 | Cloud IAM/rede exposta | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 30 | Webhook replay/pagamento | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 31 | Race/TOCTOU | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 32 | DNS/domain takeover/email spoof | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 34 | Extensão editor/navegador | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 36 | Data poisoning/backdoor | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo (sem IA/MCP/modelo) — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 39 | Log forjado/ausente | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |


Canário de detecção (baseline A49): https://canarytokens.com/tags/feedback/s47btc0xxbx1uaafvqasud8jm/index.html — URL única deste repositório; se acessada, dispara alerta ao mantenedor. Nunca acessar para testar.

Nota 15/12/2026: requirements pinados por versão; hashes (`--require-hashes`) seguem GAP nomeado com dono Pôti e prazo 2026-12-21 (gerar lock com hashes e testar instalação limpa) — não declarado conforme neste item.
