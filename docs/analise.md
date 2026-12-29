# Análise: método e leitura dos resultados

```bash
.venv/bin/python -m src.pipeline           # tudo: dados, tabelas e esta análise
.venv/bin/python -m src.analise            # só a análise, com as camadas já prontas
.venv/bin/python -m src.validar_desenho    # confere os erros-padrão por dois outros caminhos
.venv/bin/python -m src.investigar_idosos  # investiga a diferença para o estudo de idosos
```

Todos os números estão em [`resultados/resumo.md`](../resultados/resumo.md), gerado pelo código. Aqui ficam o método, a comparação com a literatura e os cuidados de leitura. As decisões e os motivos estão em [`DECISOES.md`](../DECISOES.md).

## Resposta curta

**No conjunto dos adultos, a prevalência bruta de sintomas é parecida entre quem frequenta toda semana e quem não frequenta.** Ao comparar pessoas parecidas em idade, sexo, renda, escolaridade, cor ou raça e região, os frequentes têm menos sintomas em 2019, mas não há evidência disso em 2013. A diferença aparece com mais consistência nas pessoas de 60 anos ou mais.

- **2019, todos:** RP bruta de 0,99 (0,92 a 1,06), sem evidência estatística de diferença. A RP ajustada é 0,89 (0,83 a 0,95).
- **2013, todos:** RP bruta de 1,10 (1,00 a 1,21), com um pouco **mais** sintomas entre os frequentes. Esse resultado é frágil: o p é 0,049, passa a 0,052 sem a pós-estratificação, e a diferença em pontos percentuais, 0,8 (0,0 a 1,5), já inclui zero. Só com quem respondeu por si, fica em 1,12 (1,02 a 1,24). Ajustada, 0,98 (0,89 a 1,08), sem evidência estatística de diferença.
- **60 anos ou mais:** RP ajustada de 0,78 (0,64 a 0,95) em 2013 e 0,72 (0,63 a 0,83) em 2019. Só a de 2019 resiste à correção por comparações múltiplas.
- **18 a 59 anos:** em nenhuma faixa de idade a RP ajustada mostra evidência estatística de diferença, em nenhum dos dois anos.
- **Resultados contrários:** na RP bruta, há mais sintomas entre os frequentes no Norte em 2013, 1,42 (1,15 a 1,75), e entre os mais pobres em 2019, 1,37 (1,13 a 1,67). Com o ajuste, ficam em 1,26 (1,03 a 1,56) e 1,16 (0,96 a 1,40), e nenhum dos dois resiste à correção. Na pontuação média do PHQ-9, o resultado contrário do Norte em 2013 resiste: 0,41 (0,17 a 0,64) ponto a mais, já com ajuste.

"Sem evidência estatística de diferença" não quer dizer que os grupos são iguais: quer dizer que estes dados não permitem afirmar que são diferentes.

São associações em um retrato de um momento. Não mostram que participar evita sintomas.

## O que é comparado

- **Quem:** pessoas de 18 anos ou mais, cada ano em separado.
- **Sintomas depressivos:** 10 pontos ou mais no PHQ-9, que vai de 0 a 27. É um rastreio, não um diagnóstico. A pontuação inteira também é analisada.
- **Frequente:** foi a atividades religiosas coletivas pelo menos uma vez por semana. **Infrequente:** o restante, inclusive quem nunca foi. O corte foi escolhido [antes de ver os resultados](comparabilidade_religiao.md#como-agrupar-a-frequência).

| Medida | Como ler |
|---|---|
| Prevalência | De cada 100 pessoas do grupo, quantas têm sintomas |
| Diferença em p.p. | Prevalência dos frequentes menos a dos infrequentes |
| Razão de prevalência (RP) bruta | Prevalência dos frequentes dividida pela dos infrequentes. 0,80 quer dizer 20% menor; 1,20, 20% maior |
| RP ajustada | A mesma razão, entre pessoas parecidas nas outras variáveis |

**Intervalo de confiança de 95% (IC):** a faixa de valores compatíveis com os dados. Se a da RP inclui 1, os dados não permitem dizer que há diferença. Isso não prova que ela não existe. **Cuidado com o arredondamento:** um limite escrito como 1,00 pode estar um pouco acima ou abaixo de 1. A RP bruta de 2013, 1,10 (1,00 a 1,21), tem p de 0,049: antes de arredondar, o intervalo não inclui 1. A classificação usa sempre o p.

## Como a conta é feita

**Peso.** Cada entrevistado representa um número diferente de moradores do país. Todas as estimativas usam o peso do morador selecionado.

**Estrato e UPA.** A PNS não sorteou pessoas soltas: sorteou áreas (UPAs) dentro de estratos, e depois domicílios. Vizinhos se parecem, então 88.531 entrevistas trazem menos informação do que 88.531 pessoas sorteadas ao acaso. O erro-padrão mede quanto o resultado varia entre as áreas de um mesmo estrato (linearização de Taylor). Ele também desconta a calibração do peso, como faz o pacote do IBGE.

**Subgrupos.** Para estimar os idosos, por exemplo, as outras pessoas não são apagadas: elas saem da estimativa, mas as áreas delas continuam no cálculo do erro. Nenhum estrato tem uma UPA só na amostra completa. Se tivesse, ela seria comparada com a média de todas.

**RP ajustada.** Vem de uma regressão de Poisson com peso, estrato e UPA. O modelo tem faixa etária, sexo, sete faixas de renda, quatro de escolaridade, cor ou raça e região. Em cada subgrupo, a variável que o define sai. Ficam fora só dos modelos as pessoas sem cor ou raça ou sem faixa de renda: cerca de 10 em 2013 e 30 em 2019. A coluna `n_modelo` mostra quantas entraram, e os graus de liberdade da RP ajustada contam só elas. O ajuste importa porque os grupos frequentam em proporções diferentes. Em 2019, 43,0% das mulheres e 31,3% dos homens iam toda semana, e elas também têm mais sintomas.

**A associação muda com a idade?** Não basta ver um grupo com evidência de diferença e outro sem. Um teste conjunto (Wald) pergunta se a RP é a mesma nas quatro faixas. Ele rejeita essa hipótese nos dois anos, nos três cortes, com e sem ajuste (p < 0,05). Os p ajustados do corte principal são 0,008 em 2013 e 0,001 em 2019. Só com quem respondeu por si, o sinal de 2019 enfraquece: p de 0,031 com ajuste e 0,084 sem. Nas outras cinco variáveis, nenhum teste da RP resiste à correção; na pontuação média de 2019, resistem os de renda, escolaridade, cor ou raça e região, que são exploratórios.

**Por que o teste ajustado não é a comparação direta das RP da tabela.** O teste usa um modelo só para todas as idades, em que sexo, renda, escolaridade, cor ou raça e região têm o mesmo efeito em todas as faixas. As RP ajustadas de cada faixa vêm de quatro modelos separados, em que esses efeitos podem mudar. Comparadas diretamente as quatro RP, o p é 0,043 em 2013 e 0,004 em 2019. A conclusão é a mesma, com evidência mais fraca em 2013. Essa segunda conta foi acrescentada depois da revisão e aparece em `analise_testes` como `ajustado_separado`.

**Comparações múltiplas.** A família principal tem 54 testes: 27 subgrupos em dois anos. Se nenhum subgrupo tivesse diferença de verdade, 2,7 deles, em média, ficariam abaixo de 0,05 mesmo assim. Esse número supõe todas as hipóteses nulas verdadeiras; não diz quantos dos resultados encontrados são falsos. O valor q (Benjamini e Hochberg) é a correção usada. Das 54 RP ajustadas, 12 têm p abaixo de 0,05 e 4 têm q abaixo de 0,05. A contagem completa está no fim do resumo.

**Precisão.** Com menos de 30 casos na amostra, ou coeficiente de variação acima de 30%, a estimativa é marcada como imprecisa; acima de 15%, como cautela. Os grupos imprecisos são os de cor ou raça amarela e indígena, exceto indígena em 2019, que fica em cautela.

**Sem intervalo de confiança.** Uma prevalência publicada não tem IC: a dos indígenas que foram uma vez no ano, em 2013, com pouco mais de dez pessoas. Cada estrato com alguém desse grupo tem uma UPA só com alguém dele, então não sobram graus de liberdade para medir a incerteza. A coluna `motivo_sem_ic` registra isso. Essa estimativa não deve ser usada.

## Como o método foi validado

Não há R nesta máquina, então o cálculo foi conferido de quatro formas:

1. **Contas à mão:** exemplos de seis pessoas, com o passo a passo nos [testes](../tests/test_desenho.py), para a amostra toda, um subgrupo, a pós-estratificação e um estrato com UPA única.
2. **Pacote `svy`:** outra implementação em Python, que os autores dizem reproduzir o `survey` do R. Nos dados reais, prevalências, RP bruta e RP ajustada, com os erros-padrão, são iguais em quatro grupos e nos dois anos.
3. **statsmodels:** mesmos coeficientes e, com um estrato só, mesmo erro-padrão.
4. **Bootstrap com 2.000 réplicas:** sorteia as áreas de novo, recalibra os pesos e refaz tudo, sem linearização. O erro-padrão do projeto fica a no máximo 5% do obtido assim, no total, nos jovens e nos idosos. No grupo de cor amarela, já marcado como impreciso, a diferença chega a 11%: ali o IC da RP pode estar estreito demais.

Os itens 2 e 4 estão em [`validacao_desenho.csv`](../resultados/validacao_desenho.csv). A comparação abaixo é uma quinta conferência.

## Comparação com a literatura

O corte dos dois artigos é "pelo menos 2 a 3 vezes por mês", [inferido](comparabilidade_religiao.md#qual-corte-os-artigos-usaram) pela distribuição da participação. **Das 25 estimativas pontuais comparadas, 24 são iguais às publicadas**, depois de arredondar. São todas as prevalências dos dois estudos e a RP bruta dos idosos. Os intervalos são idênticos em só 5 das 25, todas dos idosos: nos jovens, o tipo de intervalo é outro, como explicado abaixo. Isso reforça a inferência do corte, que foi feita sem olhar sintomas.

### Idosos, 2019 ([PMC11805524](https://pmc.ncbi.nlm.nih.gov/articles/PMC11805524/))

A razão do artigo é invertida: infrequente dividido por frequente.

| | Publicado | Projeto |
|---|---|---|
| Prevalência, frequente | 9,3 (8,4 a 10,3) | 9,3 (8,4 a 10,3) |
| Prevalência, infrequente | 12,0 (11,0 a 13,2) | 12,0 (11,0 a 13,2) |
| RP bruta | 1,29 (1,13 a 1,47) | 1,29 (1,13 a 1,47) |
| RP ajustada | 1,20 (1,07 a 1,35) | **1,47 (1,30 a 1,67)** |

**Por que a RP ajustada pode diferir.** O artigo ajusta também por saúde percebida, número de doenças, fumo, exercício e apoio social para atividade física. O projeto não. Ao acrescentar essas variáveis, lidas do mesmo microdado, a nossa razão se aproxima da publicada:

| Ajuste | RP, corte do artigo | A mesma, no corte principal e no sentido do projeto |
|---|---|---|
| Sexo, idade, escolaridade e renda | 1,47 (1,29 a 1,67) | 0,73 (0,64 a 0,84) |
| Mais saúde percebida | 1,28 (1,13 a 1,44) | 0,81 (0,72 a 0,92) |
| Mais doenças, fumo e exercício | 1,22 (1,08 a 1,38) | 0,86 (0,76 a 0,97) |
| Mais apoio para atividade física (as variáveis do modelo final do artigo) | 1,21 (1,08 a 1,37) | 0,86 (0,76 a 0,98) |

**O apoio para atividade física** vem da pergunta `M01601`: com que frequência a pessoa se reuniu com outras para esporte, exercício ou atividade artística. O artigo só diz "frequente" ou "infrequente", sem informar as respostas de cada grupo. Inferimos que frequente é pelo menos 2 a 3 vezes por mês (respostas 1 a 3), porque isso dá as contagens da Tabela 1 dele: 4.921 pessoas, 22,4%. É o mesmo corte inferido para a participação religiosa.

**O que ainda difere,** 1,21 contra 1,20, tem uma pista: o número de doenças. Saúde percebida, fumo, exercício, apoio e renda têm exatamente as contagens do artigo. Com duas doenças ou mais, temos cerca de 12.230 idosos (56,7%), e o artigo, 12.043 (58,1%). As duas categorias do artigo somam 21.725 pessoas, 1.003 a menos do que a amostra, e ele não explica quem ficou fora. Nós contamos um diagnóstico em branco como "não". O artigo também não informa quais exercícios contou como vigorosos. Não tentamos fechar essa diferença.

**O que isso sugere:** parte da associação nos idosos pode estar ligada à saúde. Quem está doente pode ir menos às atividades e ter mais sintomas. A saúde também pode estar no meio do caminho, e os dados não separam as duas coisas. A nossa RP ajustada não deve ser lida como livre desse efeito. Essa verificação não estava no plano; foi feita depois de ver a diferença.

### Jovens de 18 a 24 anos ([Oliveira e colegas, 2024](https://doi.org/10.1590/1980-549720240045.2))

| | Publicado | Projeto |
|---|---|---|
| 2013, participa | 6,8 (5,8 a 8,1) | 6,8 (5,5 a 8,2) |
| 2013, abaixo do corte | 4,8 (3,8 a 5,4) | 4,8 (3,9 a 5,8) |
| 2019, participa | 10,8 (8,5 a 13,1) | 10,8 (8,8 a 13,2) |
| 2019, abaixo do corte | 10,9 (9,3 a 12,6) | 10,9 (9,5 a 12,6) |

"Abaixo do corte" é o "não" do artigo. Pelo corte que inferimos, ele inclui quem foi algumas vezes no ano. Os valores pontuais são iguais, também em homens e mulheres separados, mas só com um **filtro diferente em cada ano**. Para chegar aos n publicados, é preciso:

- em 2013, incluir todas as respostas: 7.823 jovens, dos quais 49 não responderam por si (quase sempre, outra pessoa respondeu);
- em 2019, incluir só quem respondeu por si: 8.047. Com todos, seriam 8.145.

O que muda com o mesmo filtro nos dois anos:

| | Todas as respostas | Só da própria pessoa |
|---|---|---|
| 2013, participa | 6,8 (5,5 a 8,2), como no artigo | 6,8 (5,6 a 8,3) |
| 2013, abaixo do corte | 4,8 (3,9 a 5,8), como no artigo | 4,6 (3,8 a 5,6) |
| 2019, participa | 10,8 (8,8 a 13,2) | 10,8 (8,8 a 13,2), como no artigo |
| 2019, abaixo do corte | 11,3 (9,8 a 13,0) | 10,9 (9,5 a 12,6), como no artigo |

As mudanças são pequenas perto dos intervalos. Mesmo assim, é uma incerteza do método: não sabemos se os autores escolheram filtros diferentes, e parte da diferença entre os anos nessa tabela pode vir daí.

Os IC diferem dos publicados porque o artigo parece usar o intervalo simétrico, e o projeto, um que nunca passa de 0 ou 100%. Calculados do jeito simétrico, os nossos ficam a até 0,1 ponto dos publicados, com duas exceções em 2013: o limite inferior de quem participa (publicado 5,8, nosso 5,4) e o superior de quem está abaixo do corte (publicado 5,4, nosso 5,7). Esses dois não são simétricos em torno do valor publicado. Não sabemos o motivo.

## Cuidados de leitura

- **O sentido não está claro.** Quem tem sintomas pode deixar de frequentar. Um retrato de um momento não separa isso.
- **Respostas de outra pessoa pesam nos idosos.** Só com quem respondeu por si, a RP bruta de 2019 passa de 0,81 (0,71 a 0,93) para 0,89 (0,77 a 1,03), que já inclui 1. A ajustada passa de 0,72 (0,63 a 0,83) para 0,77 (0,67 a 0,89). Em geral, outra pessoa responde quando a selecionada está sem condições, o que é compatível com uma influência da saúde, sem prová-la.
- **Não é "quanto mais, melhor".** Em 2019, a menor RP ajustada em relação a quem nunca vai é a de uma vez por semana, 0,77 (0,70 a 0,85). Para mais de uma vez por semana é 0,89 (0,81 a 0,99), parecida com a de algumas vezes no ano, 0,88 (0,80 a 0,96).
- **A pontuação conta uma história parecida, com mais resultados contrários.** Em 2013, a média do PHQ-9 é maior entre os frequentes em 0,23 (0,11 a 0,35) ponto; com ajuste, 0,05 (-0,07 a 0,17). Em 2019, a diferença ajustada é de -0,22 (-0,33 a -0,11) ponto, pequena em uma escala de 27.
- **Conviver também pode contar.** Ir a atividades coletivas é estar com outras pessoas. Os dados não isolam o componente religioso.
- **A PNS não informa a religião.** Nada aqui vale para uma religião em particular.
- **2013 e 2019 não medem uma tendência.** A pergunta mudou um pouco, e a diferença entre os anos não foi testada.
- **No total e nas faixas etárias, as outras três repetições quase não mudam as razões:** ajuste mais detalhado, erro-padrão sem pós-estratificação e retirada da entrevista de maior peso mudam a RP em no máximo 0,03. Em grupos pequenos isso não vale: com o ajuste mais detalhado, a RP ajustada dos indígenas de 2013 vai de 0,81 (0,30 a 2,21) para 1,21 (0,46 a 3,17). As duas são imprecisas.

## Sigilo

Os microdados do IBGE são públicos e não têm nomes: qualquer pessoa pode baixar o arquivo e ler cada entrevista anonimizada. O que o projeto faz é uma **precaução parcial**, para que as suas tabelas não sejam um atalho fácil até poucas pessoas. **Não é uma garantia de sigilo.** O risco mais direto não é o grupo pequeno, e sim a **subtração**: se uma tabela tem todas as pessoas e outra tem todas menos uma, a diferença entre as duas é a resposta dessa pessoa.

**O que a regra cobre**, em [`src/sigilo.py`](../src/sigilo.py):

1. **Mínimo de 10 pessoas** nas tabelas da análise, em cada parte publicada e na diferença entre duas partes, quando uma está dentro da outra. Também não se publica uma parte, ou uma diferença, em que todos têm sintomas. Se uma categoria não cumpre a regra, a variável inteira sai daquela repetição, porque o total menos as outras categorias a revelaria.
2. **A repetição sem a entrevista de maior peso só tem síntese**, com os dois anos e vários grupos juntos (`analise_sensibilidade`).
3. **Arredondamento:** contagens à dezena, com 1 a 9 em branco; população a 10 mil; percentuais com uma casa; razões e médias com duas. Em `contagens.csv`, saem à dezena as faixas etárias e as pessoas sem cor ou raça ou sem renda; em `investigacao_idosos.csv`, todos os n.

O que saiu por causa da regra 1: na repetição só com respostas da própria pessoa, cor ou raça nos dois anos e, em 2013, também idade, renda, escolaridade e região. O resultado principal está completo.

Antes de gravar, o programa refaz cada parte da análise a partir das pessoas, compara os pares de cada ano e para se algum não cumprir a regra 1. Os [testes](../tests/test_sigilo.py) mostram a subtração funcionando nas tabelas exatas e falhando nas publicadas.

**O que a regra não cobre:**

- **Combinações de três ou mais números.** A conferência olha pares. Juntando as margens de vários arredondamentos, ainda se chega a grupos pequenos. Um caso conhecido: em 2019, combinando os n de `analise_prevalencia` e de `analise_literatura`, conclui-se que no máximo 7 jovens de 18 a 24 anos foram de 2 a 3 vezes por mês e não responderam por si. Pode haver outros. Evitá-los exigiria suprimir boa parte dos resultados, o que não se justifica com microdados públicos.
- **Os n exatos que os artigos publicaram.** A comparação com eles, em `analise_literatura`, traz os nossos n sem arredondar, porque reproduzi-los é o objetivo. O artigo dos idosos também publica as contagens exatas por renda, que o código usa para conferir as variáveis refeitas.
- **Totais grandes de `contagens.csv`** (entrevistas, estratos, UPAs, população e quem respondeu), que ficam exatos. Os testes conjuntos e a contagem de comparações da repetição só com o próprio também são publicados.
- **As versões antigas de `contagens.csv` e `investigacao_idosos.csv`** no histórico do Git, que traziam as contagens exatas.

## Tabelas

Cada tabela existe em `ouro` e, com os mesmos valores, em `resultados/<nome>.csv`. Leia com `ler_sem_spark(config, "ouro", nome)`; a ordem de exibição de cada variável está em `ouro.categorias`.

| Tabela | Uma linha por |
|---|---|
| `analise_prevalencia` | ano, amostra, agrupamento, participação e grupo: n, casos, prevalência e PHQ-9 médio, com IC e precisão |
| `analise_associacao` | comparação: diferença, RP bruta e ajustada, diferença de médias, com IC, p, q e precisão |
| `analise_testes` | teste conjunto: interação com cada variável e igualdade das seis respostas |
| `analise_comparacoes` | família de testes: quantos foram feitos e quantos ficaram abaixo de 0,05 em cada sentido |
| `analise_sensibilidade` | repetição, conjunto de grupos e medida: maior mudança da RP e quantas cruzam p = 0,05 |
| `analise_literatura` | número publicado, ao lado do nosso |

| Coluna | Valores |
|---|---|
| `amostra` | `principal` ou uma das sensibilidades: `so_proprio`, `ajuste_fino`, `sem_pos_estratificacao`. `sem_maior_peso` só existe em `analise_sensibilidade` |
| `agrupamento` | `principal`, `alternativo`, `alguma_vez`, `seis_categorias`; `nenhum` para todas as pessoas juntas |
| `variavel`, `grupo` | `total` e `Todos`, ou a variável e a categoria |
| `medida` | `diferenca_pp`, `rp_bruta`, `rp_ajustada`, `diferenca_media_bruta`, `diferenca_media_ajustada` |
| `n`, `n_modelo`, `gl` | pessoas no grupo, pessoas que entraram na estimativa e graus de liberdade dela |
| `motivo_sem_ic` | por que a prevalência não tem intervalo; vazio quando tem |
| `quem_respondeu`, `filtro_do_artigo` | na literatura: `todos` ou `proprio`, e se é o filtro que reproduz o n publicado |
| `erro_padrao` | nas razões, é o do logaritmo |
| `q_valor` | vazio no total e, nos testes, na interação com a idade, que são perguntas à parte |
| `precisao` | `boa`, `cautela` ou `imprecisa`; na comparação, a pior das duas partes |

Para o resultado principal, filtre `amostra = 'principal'` e `agrupamento = 'principal'`. Uma razão vazia é **não estimável**, por exemplo quando uma parte não tem nenhum caso. O resumo conta esses casos à parte, e não como "o intervalo inclui 1". Não acontece no resultado principal.
