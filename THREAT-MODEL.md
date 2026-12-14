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

## Canary token (A49) — ressalva registrada
A geração do canary (tipo URL, canarytokens.org) foi tentada em
14/12/2026 e travou no ambiente de construção (sem resposta do serviço);
nenhuma URL foi obtida, nenhuma URL de outro repositório foi reutilizada e
nenhuma foi inventada. O plantio fica como pendência nomeada do mantenedor:
gerar o token tipo URL para este repositório e registrar a URL https aqui
e no README, sem nunca acessá-la.
