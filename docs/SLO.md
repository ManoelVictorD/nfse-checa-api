# SLO e recuperação — nfse-checa-api ✓

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Capacidade medida pelos tetos da API (29/12/2026)

Demanda e utilização sem adivinhar: o serviço admite por desenho 60
requisições por minuto por cliente no padrão, lote de até 100 notas e
corpo de até 2 MiB, com conferência em memória e sem banco. A margem
para pico é o teto por cliente, que devolve 429 em vez de enfileirar
sem limite, e a perda de uma instância não perde dado, porque nenhum
estado de cliente mora no processo além da janela do limite. Cota a
conferir ao hospedar: memória para o corpo máximo vezes a concorrência
esperada e o teto de requisições da plataforma. Sem Kubernetes neste
repo, orçamento de interrupção de pods é superfície inexistente; o
teste de saturação no limite é a corrida sobre o teto por minuto em
tests/test_esp08_14_2026_12_29.py. Revisar ao mudar qualquer teto.

## Quando chamar uma pessoa (ESP-20, 2026-12-30)

Acione uma pessoa se a API der conforme para nota que deveria
reprovar, ou recusar lote valido em massa, enquanto houver emissao
dependendo da resposta e uma acao concreta disponivel, como desligar
a rota, voltar a versao anterior ou corrigir a regra. Sem impacto
visivel para quem emite, sem urgencia de prazo fiscal e sem conserto
ao alcance, o episodio entra no registro e na fila de correcao, nao
no telefone de ninguem.
