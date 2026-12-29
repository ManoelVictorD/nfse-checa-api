# Produto — nfse-checa-api ✓



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: práticas vigentes (passada de 26/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem amostra, usuário ou métrica afirmada. Medição é local quando existir, sem telemetria de terceiros.

### Feature toggles com ciclo de vida

Fonte: Hodgson e Fowler, Feature Toggles. Todo toggle admitido tem tipo, dono, prazo ou condição de remoção e teste nos dois estados; experimento só liga com hipótese e métrica de guarda registradas antes.

| Toggle | Tipo | Dono | Remoção | Teste nos dois estados |
|---|---|---|---|---|
| documentação Swagger só nasce ligada em desenvolvimento | permissão | mantenedor | sem remoção, desligada por padrão fora de desenvolvimento e revisada a cada rota nova | ligada em desenvolvimento e desligada fora dele, teste nos dois estados |
| NFSE_API_KEY exige header de chave quando configurada | permissão | mantenedor | sem remoção, é trava de acesso do dono da instância | com chave exigida e sem chave configurada testados |
| severidade por data de referência na virada de 01/01/2027 | lançamento | mantenedor | remover o ramo de alerta quando o erro estiver vigente e provado | data antes e depois da virada testadas |

### Árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): notas NFS-e conferidas em lote antes da emissão, com veredito por nota e regra nomeada do que falta de IBS e CBS nos dois leiautes. Definição registrada sem telemetria coletada hoje; medição local, sem inventar dado.

Oportunidades a partir da dor real:
- nota sem grupo de IBS e CBS passa em dezembro e barra em janeiro
- leiaute antigo e novo convivem e ninguém sabe qual regra vale
- XML malicioso com XXE entra no lote junto das notas boas
- erro apontado sem campo nem correção vira retrabalho cego

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| API livre de conferência em lote com catálogo de regras com fonte | adotada | veredito por nota com campo e correção nomeados |
| validar só o esquema XML, sem regra de IBS e CBS | descartada | esquema válido ainda barra na regra fiscal nova |
| conferir nota a nota na mão no emissor | descartada | lote existe porque a mão não escala nem registra |
| emitir a nota corrigida pela pessoa | descartada | conferir é o escopo, emitir é ato do emissor |

Hipótese e teste de suposição com limiar antes de construir: veredito com campo e correção faz o emissor corrigir antes de janeiro sem ler a nota técnica inteira. Teste: lote fictício com nota sem IBS e CBS; limiar hipotético de nomear regra, campo e correção a partir da resposta. Sem amostra coletada.

### Kano (hipótese, sem amostra)

Classificação hipotética nas classes obrigatória, desempenho, atrativa, indiferente e reversa, sem questionário aplicado e sem coeficiente inventado. Regra de decisão: obrigatória incompleta reprova lançamento; indiferente e reversa só permanecem ou são recusadas com a justificativa registrada.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| leitura segura de XML sem resolver entidade externa | obrigatória | nota maliciosa não pode virar execução nem leitura de arquivo |
| veredito por nota com regra, campo e correção nomeados | obrigatória | apontar sem dizer onde não corrige nada |
| conferência em lote nos dois leiautes | desempenho | quanto mais nota conferida de uma vez, menos surpresa em janeiro |
| severidade que muda com a data de referência | desempenho | alerta em dezembro e erro em janeiro, declarado |
| catálogo de regras com fonte e data | atrativa | auditoria da regra sem a pessoa pedir |
| exemplos fictícios rotulados, incluindo caso XXE | atrativa | testa sem expor nota real de ninguém |
| tema visual do checador no navegador | indiferente | não muda veredito; justificativa registrada |
| exportar o resumo em planilha | indiferente | JSON resolve; mantida só se custo baixo |
| aceitar XML com entidade externa resolvida | reversa | abre XXE dentro do conferidor; recusada |
| afirmar conformidade fiscal completa da nota | reversa | conferência cobre as regras nomeadas, não tudo; recusada |

### CD3: custo de atraso dividido pela duração

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto, unidade relativa de 1 a 10, sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão; dependência obrigatória e item de data fixa não são substituídos pela razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| guia de correção por regra com exemplo antes e depois | 9 | 1 | 9,00 |
| resumo do lote agrupado por regra para corrigir em massa | 8 | 2 | 4,00 |
| regra nova da nota técnica com fonte e exemplo fictício | 6 | 2 | 3,00 |
| conferência de duplicidade de chave entre lotes | 6 | 3 | 2,00 |
| exemplo trabalhado do leiaute antigo para o novo | 4 | 2 | 2,00 |

### Pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, cada uma convertida em mitigação, sinal de alerta precoce ou decisão registrada, com dono:

- Causa: nota técnica muda regra e o catálogo envelhece. Resposta: mitigação: regra com fonte e data e catálogo consultável; dono: mantenedor.
- Causa: emissor lê conforme como garantia fiscal total. Resposta: mitigação: limite honesto declarado junto do veredito; dono: mantenedor.
- Causa: XML com XXE passa disfarçado no lote. Resposta: sinal precoce: exemplo XXE rotulado e leitura segura testada; decisão: entidade externa nunca resolve; dono: mantenedor.
- Causa: severidade da virada de ano é aplicada na data errada. Resposta: mitigação: data de referência explícita na resposta e teste nas duas datas; dono: mantenedor.
- Causa: nota real de cliente é colada no checador público. Resposta: mitigação: checador no navegador sem sair da página e exemplos fictícios rotulados; dono: mantenedor.

### Mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade e posicionada por importância e evidência observável. O quadrante importante e sem evidência é testado primeiro; opinião sem observação conta como ausência de evidência.

| Suposição | Tipo | Importância | Evidência | Teste do quadrante importante sem evidência | Decisão registrada |
|---|---|---|---|---|---|
| emissor quer corrigir antes de janeiro, não só saber que barrou | desejabilidade | alta | baixa | lote fictício com erro e observação da correção feita | perseverar se campo e correção bastarem; pivotar a resposta se não bastarem |
| vinte regras nomeadas cobrem o que barra na virada | viabilidade | alta | média | notas fictícias variadas contra o catálogo | regra nova entra com fonte onde faltar cobertura |
| catálogo com fonte é mantido atual sem esforço grande | factibilidade | média | média | adicionar regra guiada com exemplo e registrar o atrito | pivotar o processo se a regra nova travar |
| data de referência declarada evita susto na virada | desejabilidade | alta | baixa | mesma nota fictícia em dezembro e em janeiro | reforçar a data na resposta se ela passar batida |
| lote grande responde rápido o bastante para o fluxo do emissor | viabilidade | média | média | lote fictício no limite declarado de notas | otimizar onde o lote travar, sem inventar uso real |
| checador no navegador basta para quem não integra API | factibilidade | média | média | conferir exemplo fictício só na página | perseverar se o fluxo fechar sem sair da página |

### Mapa de impacto

Objetivo mensurável no centro, atores que podem ajudar ou bloquear, impacto como mudança de comportamento observável, entregável ligado a impacto nomeado e suposição testável, sem entrega órfã. Fonte: Gojko Adzic, Impact Mapping. Replanejamento registrado quando o impacto for atingido ou a entrega não mover o comportamento.

Objetivo: notas NFS-e conferidas em lote antes da emissão, com veredito por nota e regra nomeada do que falta de IBS e CBS nos dois leiautes.

| Ator | Impacto (comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| emissor de NFS-e | corrige a nota antes da virada com campo e correção nomeados | veredito por nota com regra nomeada | o lote fictício é corrigido a partir da resposta |
| sistema que emite em lote | confere antes de enviar e agrupa o erro por regra | resumo do lote por regra | erro repetido vira correção em massa |
| mantenedor | adiciona regra só com fonte, data e exemplo fictício | catálogo de regras consultável | regra nova entra testada e datada |
| dono da instância | exige chave de acesso quando expõe a API | header de chave configurável | sem chave válida a rota não responde |

## ESP-01 Produto: teste de porta falsa e sensibilidade de preço de Van Westendorp (passada de 29/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem exposição feita, sem amostra coletada e sem demanda, clique ou preço afirmado como fato. As duas práticas desta passada completam as nove do catálogo ESP-01 neste repo.

### Teste de porta falsa

Candidata ainda sem demanda provada: aviso quando uma nota técnica ou release mudar regra de conferência da NFS-e, com o que muda na severidade de cada veredito e a data em que passa a barrar. Ponto de entrada real na demonstração, junto ao catálogo de regras com fonte e data e ao veredito nota a nota do lote conferido, sugerindo disponibilidade sem cobrar por algo inexistente. Fonte: Testing Business Ideas, seção 2.5 Fake Door.

- Hipótese declarada antes da exposição: quem integra a conferência quer saber antes de a desconformidade virar erro que barra a nota, e não descobrir na emissão de janeiro.
- Limiar de decisão definido antes da exposição: construir só se, na janela registrada, os pedidos de aviso superarem os cliques sem pedido e houver pedidos de contador e de desenvolvedor de emissor; expostos, cliques e pedidos anotados antes de decidir, sem XML de cliente enviado para a porta.
- Clique leva a aviso honesto de que ainda não existe, com pedido de aviso opcional, sem cobrança e sem coleta além do pedido.
- Registro do resultado: hipótese, limiar, expostos, cliques e pedidos anotados nesta seção ao fim da janela; sem exposição feita até 29/12/2026, nenhum número é afirmado e a decisão fica pendente da janela.
- Retirada do artefato: a porta sai do ar ao fim da janela do teste, construída ou não a candidata, sem manter promessa no lugar onde a necessidade aparece.

### Sensibilidade de preço de Van Westendorp

Decisão de preço ainda sem faixa provada. Conceito precificado declarado antes da coleta: acesso hospedado à API que confere NFS-e e DPS em lote nos leiautes 1.01 e 1.02, apontando o que falta de IBS/CBS, Simples Nacional e locação, com fonte e data de cada regra. Unidade de cobrança declarada: reais por mês, por mil notas conferidas. Perfil e tamanho da amostra: contador e desenvolvedor de emissor ou ERP que não pode conferir nota a nota na mão na virada do leiaute; amostra alvo declarada como estimativa de coleta: 25 respondentes desse perfil, sem amostra coletada até 29/12/2026. Fonte: CRAN, pacote pricesensitivitymeter, Van Westendorp Price Sensitivity Meter Analysis.

Quatro perguntas abertas, nesta ordem, sem valor sugerido na pergunta:
1. Barato demais a ponto de duvidar da qualidade: abaixo de que valor mensal por mil notas você duvidaria que cada regra de IBS/CBS carrega fonte e data conferidas?
2. Barato: a partir de que valor a API pareceria barata diante de descobrir em janeiro a nota barrada pelo campo que faltava em dezembro?
3. Caro: a partir de que valor ela começaria a parecer cara, mas ainda cogitável a cada nota técnica nova do leiaute nacional?
4. Caro demais para considerar: acima de que valor você nem cogitaria assinar e voltaria a conferir XML por XML na mão antes de emitir?

- Respostas fora da ordem crescente entre as quatro perguntas são contadas como inválidas, registradas com a contagem e excluídas das curvas por critério declarado antes da coleta, sem correção silenciosa do valor respondido.
- Leitura: curvas acumuladas das quatro respostas sobre a mesma escala de preço; faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal; ponto de indiferença e ponto ótimo lidos só como referência de percepção, nunca como demanda provada.
- Decisão final cruzada com custo de manter o conceito, margem necessária e teste real de compra antes de qualquer preço virar oferta; percepção de preço sozinha não autoriza cobrar.
- Registro do resultado: conceito, unidade, perfil, tamanho da amostra, respostas inválidas, curvas, os quatro pontos e a decisão tomada anotados nesta seção quando a coleta rodar; sem coleta feita até 29/12/2026, nenhuma faixa é afirmada.
