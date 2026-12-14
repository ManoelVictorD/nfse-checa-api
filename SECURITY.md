# Política de Segurança — nfse-checa-api

## Versões suportadas

| Versão | Suporte |
|---|---|
| 1.x | ✅ correções de segurança |

## Como reportar uma vulnerabilidade

Use o **private vulnerability reporting** do GitHub (aba Security →
"Report a vulnerability") ou escreva para victorduarterabelo@gmail.com.
Não abra issue pública com detalhe explorável antes da correção.
Resposta inicial em até 7 dias; correção publicada com crédito ao relator,
se desejado.

## Práticas aplicadas

- Nenhum segredo no código (Gitleaks + TruffleHog verificados em CI).
- Dependências fixadas, auditadas (pip-audit, Trivy, Socket.dev, Dependabot).
- SAST bloqueante (Semgrep + CodeQL security-extended) e DAST (ZAP) no site.
- XML de terceiros tratado como hostil: teto de bytes por nota e do corpo
  (inclusive *chunked*), recusa de DTD/entidades antes do parsing
  (anti-XXE e anti-"billion laughs"), parser `defusedxml` com
  `forbid_dtd`/`forbid_entities`/`forbid_external`, tetos de
  elementos/profundidade/texto/atributos e recusa de XInclude.
- API: rate limiting, headers de segurança, erro genérico sem vazar
  detalhe, chave de API obrigatória em produção (fail-closed).
- Privacidade: o XML enviado não é gravado nem logado; a conferência é em
  memória e a demo roda 100% no navegador.
- Demonstração web: CSP restritiva, sem recursos externos, console silencioso.
