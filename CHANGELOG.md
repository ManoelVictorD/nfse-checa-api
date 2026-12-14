# Changelog

## 1.0.0 — 2026-12-14

- Primeira versão pública: conferência de NFS-e/DPS em lote (até 100
  notas) nos leiautes 1.01 e 1.02 (NT 009), com detecção de leiaute,
  veredito por nota e resumo do lote.
- Catálogo de 20 regras com fonte e data: IBS/CBS (CST, cClassTrib,
  cIndOp, gIBSCBS, CST que dispensa o grupo), Simples Nacional
  (regApIBSCBSSN/cAtvSN), locação/condomínio, chave com série
  alfanumérica, CNPJ/CPF com dígito verificador e duplicidade no lote.
- Leitura segura de XML: anti-XXE e anti-"billion laughs" (recusa de
  DTD/entidades + defusedxml), tetos de payload/estrutura e corpo lido em
  fluxo com limite (vale para chunked).
- API FastAPI com OpenAPI, CLI, Docker e checador web no GitHub Pages
  (100% no navegador, exemplos fictícios rotulados).
- CI completo de Cybersecurity e fuzzing do parser de XML.
