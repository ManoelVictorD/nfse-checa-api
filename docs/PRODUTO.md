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

## Escolha, prazo, pontuação, metas e jornada, 02/01/2027

### Análise conjunta de escolha

Decisão que esta análise sustenta: montar o acesso mantido à conferência de NFS-e e DPS sem adivinhar o que contador e desenvolvedor de emissor valorizam entre lote, regra com fonte e forma de integração. Em vez de perguntar atributo por atributo, a pessoa escolhe entre perfis completos combinados, e a troca aceita em cada escolha revela o peso de cada atributo.
Quem escolhe: contador e desenvolvedor de emissor ou ERP que precisam conferir nota em lote na virada do leiaute 1.02 e não podem olhar nota a nota na mão. Só entra na amostra quem vive a situação descrita, com triagem registrada junto das respostas.
Atributos e níveis, tirados do produto real e das candidatas registradas neste documento:

- cobertura de leiaute e regra: leiautes 1.01 e 1.02 com IBS/CBS, Simples Nacional e locação; ou só o 1.02; ou só presença do grupo de IBS/CBS.
- tamanho do lote conferido: até 100 notas por chamada com resumo por veredito; ou 10 por chamada; ou uma nota por vez.
- explicação do achado: regra com fonte, data, campo exato e como corrigir; ou só o código da regra; ou só o veredito final.
- forma de integração: API hospedada, biblioteca local e checador no navegador sem enviar o XML; ou só API; ou só checador manual.
- preço por mil notas conferidas: menor, intermediário ou maior dentro da faixa que a coleta de sensibilidade de preço indicar, sem valor fechado antes dela.

Proibição declarada antes de montar os perfis: nenhum perfil promete aceite da prefeitura, guarda o XML conferido ou trata desconformidade de dezembro como erro retroativo, porque a severidade depende da data de referência declarada. Combinação proibida não entra em perfil nenhum, nem para testar limite.
Tarefa de escolha: em cada tarefa, dois ou três perfis completos lado a lado, mais a opção de não escolher nenhum. Estimativa de planejamento: 12 tarefas por pessoa, ordem dos perfis variando entre pessoas e perfil repetido de conferência no meio, sem aviso.
Hipótese declarada antes da coleta: regra com fonte e data e campo exato para corrigir pesa mais que lote maior, e conferir sem enviar o XML é obrigação para quem lida com nota de cliente. Hipótese é aposta registrada, não resultado.
Amostra alvo: estimativa de planejamento de 25 pessoas válidas do perfil acima, antes de ler qualquer utilidade. Não é contagem de gente já ouvida.
Leitura, só depois da coleta: utilidades parciais por nível e importância relativa de cada atributo, com a incerteza declarada ao lado. Simulação de perfil novo só dentro dos níveis testados, nunca extrapolando nível que ninguém escolheu. A decisão final cruza utilidade e importância com o custo de construir e manter cada nível e com teste real de uso ou de compra, porque escolha declarada em tarefa não é compra.
Registro: análise não executada até 02/01/2027, sem coleta, sem respondente e sem utilidade calculada. Nenhum número de demanda, preferência ou preço é afirmado aqui. Quando a coleta rodar, amostra real, tarefas aplicadas, utilidades parciais, importância relativa, simulações dentro dos níveis testados e a decisão tomada entram nesta seção, e a hipótese acima é conferida contra o resultado.

### Priorização MoSCoW por prazo fixo

Prazo fechado nomeado: o fechamento do ciclo de janeiro de 2027, primeiro mês em que nota sem IBS/CBS deixa de ser só desconformidade e passa a barrar a emissão. A data não se move quando o trabalho aperta; quem cede é o escopo, rebaixando ou cortando requisito pelas categorias abaixo. Nenhuma data de cliente, demanda, usuário, métrica ou preço é afirmada como fato: o marco é do próprio produto e a classificação vale para esse prazo.
Repartição do esforço do prazo, como estimativa de planejamento: Must Have com 55 por cento, no teto de sessenta por cento ou abaixo dele; Should Have com 25 por cento; Could Have com 20 por cento, em torno de vinte por cento como contingência que absorve atraso sem tocar no núcleo. Must Have só entra quando, sem o item, a entrega perde o sentido ou fica ilegal, insegura ou inviável.

#### Must Have, sem o qual a entrega não sai neste prazo

- catálogo das regras com fonte e data de cada uma, cobrindo grupo gIBSCBS, CST, cClassTrib e cIndOp: sem a origem da regra, o contador não defende o achado diante do cliente.
- severidade pela data de referência, alerta em dezembro de 2026 e erro a partir de 01/01/2027: a mesma nota muda de veredito com o calendário e a API precisa dizer isso.
- caso inverso de isenção, imunidade e documento específico sem o grupo de IBS/CBS: exigir o grupo onde a Nota Técnica 009 manda não trazer reprova nota certa.

#### Should Have, importante e cortável se o prazo apertar

- lote de até 100 notas com resumo por veredito e por leiaute: é o uso de quem confere a base inteira do emissor de uma vez.
- exemplos fictícios rotulados, conforme, sem IBS/CBS, Simples, isento e XXE: deixa testar a integração sem expor nota real de cliente.

#### Could Have, contingência em torno de vinte por cento do esforço

- relatório do lote exportável para anexar ao chamado do emissor: organiza a correção fora da API e entra com folga no prazo.
- biblioteca local para conferir dentro do próprio ERP, sem chamada externa: atende quem não pode mandar XML para fora, depois do núcleo pronto.

#### Won't Have this time, exclusão registrada para este prazo

- emissão ou transmissão da NFS-e para a prefeitura: conferir antes é o produto; emitir é outro sistema, com certificado e responsabilidade próprios.
- armazenamento dos XMLs conferidos para montar base de notas: guardar nota de terceiro criaria risco fiscal e de privacidade sem necessidade.

Item novo que aparecer no meio do prazo entra na fila e não empurra a data: quem cede é o escopo, nunca o prazo nomeado acima. Mudança de categoria só com registro datado nesta seção e motivo escrito, para a exclusão registrada não voltar por conversa informal.

### Pontuação RICE das iniciativas candidatas

Janeiro é o mês em que a desconformidade vira recusa, e cada regra nova da Nota Técnica muda o veredito de milhares de notas. As candidatas foram ordenadas por evitar recusa em produção.

Período nomeado: janeiro de 2027. Alcance em lotes conferidos estimados no cenário de planejamento: número declarado como estimativa de planejamento para comparar candidatas, nunca métrica de usuário, demanda ou receita afirmada como fato, porque não há medição de uso registrada neste documento. Impacto por pessoa na escala fixa de 3 maciço, 2 alto, 1 médio, 0,5 baixo e 0,25 mínimo. Confiança em 100, 80 ou 50 por cento conforme a evidência da estimativa. Esforço total de produto, design e engenharia em pessoas-mês, com mínimo de meio mês. Fórmula refeita em cada linha: pontuação igual a alcance vezes impacto vezes confiança, dividido pelo esforço.

| Iniciativa candidata | Alcance estimado | Impacto | Confiança | Esforço em pessoas-mês | Pontuação RICE |
|---|---|---|---|---|---|
| regras da entrega do Simples Nacional incorporadas com fonte e data da nova versão | 900 | 3 | 80 por cento | 1,5 | 1440 |
| validação de esquema XML além das regras de negócio, com erro de estrutura nomeado | 700 | 2 | 80 por cento | 1 | 1120 |
| catálogo de regras versionado, com o que mudou entre versões e desde quando | 500 | 2 | 50 por cento | 0,5 | 1000 |
| relatório do lote agrupado por regra e por campo, pronto para o time do emissor | 800 | 1 | 80 por cento | 1 | 640 |
| pacotes de integração para Python e Node com os vereditos tipados | 600 | 1 | 80 por cento | 1,5 | 320 |

Motivo de cada estimativa, na mesma ordem da tabela:

- regras da entrega do Simples Nacional incorporadas com fonte e data da nova versão: o Simples é onde o volume de nota pequena mora e a regra chegou por último.
- validação de esquema XML além das regras de negócio, com erro de estrutura nomeado: nota malformada hoje pode passar como conforme de negócio e cair na prefeitura.
- catálogo de regras versionado, com o que mudou entre versões e desde quando: veredito que muda sem aviso quebra a confiança de quem integrou.
- relatório do lote agrupado por regra e por campo, pronto para o time do emissor: achado solto nota a nota não vira correção no código de quem emite.
- pacotes de integração para Python e Node com os vereditos tipados: fricção de integração é onde a conferência prévia é abandonada.

Ordenação resultante: 1º regras da entrega do Simples Nacional incorporadas com fonte e data da nova versão (1440); 2º validação de esquema XML além das regras de negócio, com erro de estrutura nomeado (1120); 3º catálogo de regras versionado, com o que mudou entre versões e desde quando (1000); 4º relatório do lote agrupado por regra e por campo, pronto para o time do emissor (640); 5º pacotes de integração para Python e Node com os vereditos tipados (320). Limiar de corte deste ciclo: pontuação de 350 ou mais entra no próximo ciclo, o que seleciona 4 de 5 candidatas; abaixo do limiar, a iniciativa fica na fila e só sobe com estimativa nova registrada. A ordem não é regra rígida diante de dependência obrigatória ou item indispensável: item fora da ordem exige motivo escrito e datado nesta seção, e a tabela é reavaliada quando qualquer estimativa mudar.

### OKR do ciclo

O rumo do ciclo é nenhuma nota ser recusada por campo de IBS/CBS que dava para conferir antes. Veredito sem fonte não cumpre o objetivo, por mais rápido que responda.

Ciclo declarado: primeiro trimestre de 2027. Objetivo qualitativo: emissor descobre antes da prefeitura o que falta na nota, com a regra, a fonte e o campo exato para corrigir.
Resultados-chave mensuráveis, cada um com valor de partida verificável no estado atual do produto, meta do ciclo e evidência fácil de conferir. Nenhum cliente, demanda ou métrica de uso é inventado como fato: partida é o que o repositório mostra hoje e meta é compromisso de produto, não promessa a terceiro.

- Resultado-chave 1: regras do catálogo com fonte, data e campo conferido declarados. Partida: 20 regras no catálogo atual, nos leiautes 1.01 e 1.02. Meta: 100 por cento das regras com os três campos, contadas a cada versão do catálogo. Evidência: resposta de GET /v1/regras conferida por teste automático.
- Resultado-chave 2: exemplos fictícios rotulados cobrindo os vereditos e os casos de borda. Partida: 5 exemplos fictícios, conforme, sem IBS/CBS, Simples, isento e XXE. Meta: 10 exemplos cobrindo também locação, condomínio e leiaute inferido. Evidência: exemplos versionados executados na suíte e no checador do navegador.
- Resultado-chave 3: XMLs conferidos guardados depois da resposta. Partida: checador do navegador não envia a nota e a API responde sem arquivar o lote. Meta: 0 XMLs armazenados, provado em teste de retenção. Evidência: teste que confere ausência de arquivo e de registro após a chamada.

Conferência ao longo do ciclo registrada e datada nesta seção, sem transformar a lista em lista de tarefas: resultado-chave descreve resultado, não atividade. Ao fim do ciclo, nota de 0 a 1 por resultado a partir da evidência, com média em torno de 0,6 a 0,7 tratada como sinal de ambição saudável e nota cheia repetida tratada como meta pouco ambiciosa para o ciclo seguinte. A nota nunca avalia pessoa.

### Mapeamento de histórias do usuário (story mapping, A206)

Pessoa da história: desenvolvedor de emissor com a fila de notas do mês para liberar e contador cobrando o campo exato. Começo nomeado: ver a primeira nota recusada ou marcada como desconforme. Fim nomeado: liberar o lote corrigido sabendo qual regra cada nota atende. A espinha dorsal abaixo conta os passos na ordem em que a pessoa os vive, da esquerda para a direita, cada passo com frase curta de verbo e não nome de funcionalidade. Os detalhes pendurados em cada passo vão de cima para baixo, do indispensável ao refinamento, e os cortes horizontais formam fatias de entrega que atravessam a jornada inteira em vez de entregar uma parte perfeita com o resto faltando.

1. Colar ou enviar a nota suspeita:
   - usar o checador do navegador sem enviar o XML.
   - mandar o lote pela API com a data de referência.
2. Ler o veredito por nota:
   - separar conforme, alerta, desconforme e inválida.
   - ver o leiaute detectado e a origem da detecção.
3. Entender o achado:
   - abrir a regra com fonte e data.
   - ver o campo exato, como gIBSCBS, CST e cClassTrib.
4. Corrigir no emissor:
   - ajustar o preenchimento na origem.
   - conferir o caso inverso de isenção sem o grupo.
5. Rechecar o lote inteiro:
   - comparar o resumo por veredito antes e depois.
   - guardar o relatório para o contador.

Cortes de entrega, do esqueleto que anda ao refinamento:
- Esqueleto que anda: uma nota conferida com veredito, regra com fonte e campo para corrigir.
- Fatia seguinte: lote de 100 notas com resumo e exemplos fictícios para testar a integração.
- Fatia posterior: relatório agrupado por regra e pacotes de integração tipados.

Lacuna nomeada no mapa: a correção ainda acontece fora da API, no emissor; o relatório agrupado por regra é a ponte que falta entre achado e conserto. Lacuna escrita é trabalho visível na fila, nunca passo escondido da jornada. Quando um passo mudar de lugar ou uma fatia for cortada, o mapa é atualizado nesta seção com data e motivo, e a fatia entregue continua atravessando a história do começo ao fim.
