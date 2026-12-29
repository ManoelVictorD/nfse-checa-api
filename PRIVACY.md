# Privacidade — nfse-checa-api ✓

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## XML conferido não fica: prazo zero e impacto (29/12/2026)

A conferência é em memória: o XML do lote entra, o veredito sai e nada
do conteúdo é gravado nem logado, portanto o prazo de retenção do XML
é zero e a eliminação é o fim da própria requisição, sem cópia em
banco, arquivo ou backup do serviço para apagar depois. O que pode
existir é o registro operacional sem conteúdo, método, rota, status e
duração, guardado pelo tempo de operação de quem hospeda e eliminado
no ciclo de rotação de logs dessa hospedagem. Nenhuma hipótese do
artigo 16 é invocada para conservar nota de cliente. Impacto, artigos
5, XVII, e 38: a nota pode conter dado de emitente e tomador, e o
risco alto seria vazamento ou retenção indevida desse conteúdo; as
mitigações são não gravar, não logar corpo, limitar corpo e lote,
exigir chave em produção e responder sem ecoar o XML. Com essas
medidas, não há operação de alto risco residual a relatar; se a API
passar a guardar lote ou histórico por cliente, o relatório de
impacto precisa ser produzido antes.
