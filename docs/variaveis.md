# Variáveis usadas no projeto

Tudo o que está aqui foi conferido em dois documentos do IBGE, para cada ano: o dicionário de variáveis e o arquivo de leitura SAS. A definição que o código usa fica em [`config/variaveis.yaml`](../config/variaveis.yaml). Para repetir a conferência:

```bash
python -m src.conferir_variaveis
```

O programa também compara as regras de análise (corte do PHQ-9, pontos, idade mínima, regiões, agrupamentos) com uma cópia guardada no código. Mudar uma regra exige mudar nos dois lugares. Nos microdados, confere se cada campo está preenchido em quem deveria e vazio nos demais.

| Ano | Dicionário (aba) | Leitura SAS | Microdados |
|---|---|---|---|
| 2013 | `dicionario_PNS_microdados_2013.xls` ("PNS 2013") | `input_PNS_2013.sas` | `PNS_2013.txt`: 222.385 registros de 1.484 colunas |
| 2019 | `dicionario_PNS_microdados_2019.xls` ("dicionário pns") | `input_PNS_2019.sas` | `PNS_2019.txt`: 293.726 registros de 1.548 colunas |

Nas citações, a página é a do arquivo PDF. Origem e hash de cada arquivo estão em `manifesto/downloads_ibge.json`.

## Quem entra na análise

O arquivo mistura domicílios sem entrevista, moradores comuns e o morador selecionado. Religião e sintomas depressivos só existem para o selecionado que deu a entrevista individual: `entrevista_individual` (M001) = 1.

| Contagem, sem peso | 2013 | 2019 |
|---|---|---|
| Domicílios com entrevista | 64.348 | 94.114 |
| Moradores selecionados | 64.308 | 94.114 |
| Entrevistas individuais | 60.202 | 90.846 |
| Das quais, 18 anos ou mais | 60.202 | 88.531 |
| Pessoas de 18 anos ou mais representadas (soma dos pesos) | 145.572.210 | 159.171.311 |

Os 64.348 domicílios e as 60.202 entrevistas de 2013 são os mesmos números das tabelas 6 e 7 do plano amostral (p. 14 e 16). Para 2019 não há documento equivalente entre os arquivos baixados: as contagens são do próprio microdado.

Religião e os nove itens de sintomas estão preenchidos em todas as entrevistas individuais dos dois anos.

## Desenho amostral

Fonte principal: Plano Amostral da PNS 2013. Para 2019, o manual de entrevista (`doc5591.pdf`, p. 41 a 44).

**Três estágios** (Plano Amostral, p. 3 e 4). O IBGE sorteia áreas, depois domicílios dentro delas e, em cada domicílio, um morador adulto (18 anos ou mais em 2013; 15 ou mais em 2019).

- **UPA (`UPA_PNS`)**: a unidade primária de amostragem, isto é, a área sorteada. É um setor censitário ou um conjunto de setores vizinhos com pelo menos 60 domicílios (manual de 2019, p. 42). Pessoas da mesma UPA se parecem, então a amostra traz menos informação do que o número de entrevistas sugere.
- **Estrato (`V0024`)**: o grupo de UPAs dentro do qual o sorteio foi feito. É o mesmo da Amostra Mestra, usada em outras pesquisas do IBGE (Plano Amostral, p. 3).
- **Domínio de divulgação**: o recorte para o qual a amostra foi dimensionada: Brasil, grande região, UF, região metropolitana, capital e restante da UF (Plano Amostral, p. 5 e 9).
- **Domínio de projeção, ou pós-estrato (`V00293`)**: a combinação de área, sexo e faixa de idade usada para calibrar o peso do selecionado. As faixas são 18 a 24, 25 a 39, 40 a 59 e 60 ou mais (Plano Amostral, p. 17). Em 2019, os dados mostram também a faixa de 15 a 17.

**Qual peso usar.** `V00291`, o peso do morador selecionado com calibração. O dicionário diz que ele é "usado no cálculo de indicadores de morador selecionado". `V00281` é o peso do domicílio e de todos os moradores: não serve aqui.

O peso do selecionado parte da chance de sorteio, inclui o número de adultos do domicílio, corrige a falta de resposta por sexo e é ajustado aos totais de sexo e idade (Plano Amostral, p. 15 e 17). O programa de conferência refaz esse último passo para todas as entrevistas dos dois anos: `V00291 = V0029 × V00292 / soma de V0029 no pós-estrato`.

**Erro-padrão.** Precisa considerar peso, estrato e UPA. O [pacote do IBGE para R, PNSIBGE 0.2.1](https://github.com/cran/PNSIBGE/blob/master/R/pns_design.R), declara UPA dentro de estrato, começa do peso sem calibração (`V0029`) e pós-estratifica por `V00293` com os totais de `V00292`. A estimativa pontual é a mesma obtida com `V00291`; o erro-padrão pode mudar um pouco. É a referência para a etapa 5.

**Cuidados**

- Subgrupos (idosos, mulheres, 18 anos ou mais em 2019) são estimados como domínios, sem apagar as outras linhas antes de calcular o erro.
- Nenhum estrato tem uma só UPA na amostra completa. Dentro de um subgrupo isso pode acontecer.
- Os pesos variam muito. Em 2019, uma única entrevista vale 113.277 pessoas, contra uma mediana de 991 entre pessoas de 18 anos ou mais. Vale testar se algum subgrupo pequeno depende dela.
- `V0024` e `UPA_PNS` só fazem sentido dentro do mesmo ano.

## Sintomas depressivos (PHQ-9)

Os nove itens são `N010` a `N018` nos dois anos. O manual de 2019 diz que essas perguntas foram baseadas no PHQ-9 (p. 243 e 244); o de 2013 só informa que servem para identificar estados de depressão (p. 170).

A PNS pergunta em ordem diferente da original:

| Item do PHQ-9 | Conteúdo | Código na PNS | Nome no projeto |
|---|---|---|---|
| 1 | Pouco interesse ou prazer | N012 | `phq1_interesse` |
| 2 | Deprimido, "pra baixo" | N016 | `phq2_humor` |
| 3 | Sono | N010 | `phq3_sono` |
| 4 | Cansaço | N011 | `phq4_energia` |
| 5 | Apetite | N014 | `phq5_apetite` |
| 6 | Sentir-se um fracasso | N017 | `phq6_fracasso` |
| 7 | Concentração | N013 | `phq7_concentracao` |
| 8 | Lentidão ou agitação | N015 | `phq8_movimento` |
| 9 | Pensar em se ferir ou em morrer | N018 | `phq9_morte` |

- O 9º item é o `N018`, também o último a ser perguntado. A ordem original foi conferida no [questionário em inglês](https://www.phqscreeners.com/images/sites/g/files/g10060481/f/201412/PHQ-9_English.pdf).
- **Não pertencem ao PHQ-9**, embora estejam no módulo N: `N001` a `N008` (saúde geral, locomoção e dor no peito), `N00101` em 2019 e `N019` a `N023` em 2013 (audição e visão). `N009` não existe em nenhum dos dois anos.
- A PNS codifica as respostas de 1 a 4. O PHQ-9 vai de 0 a 3, então é preciso subtrair 1. Quem somar os códigos direto erra o resultado em 9 pontos.
- A segunda resposta é "menos da metade dos dias" na PNS e "vários dias" (*several days*) no original.
- O código 9, "Ignorado", existe no dicionário de 2019, mas não aparece em nenhuma entrevista. Ele não vale pontos: se aparecesse, a conferência acusaria.
- PHQ-9 de 10 ou mais indica sintomas, não diagnóstico. O próprio manual de 2019 avisa isso (p. 244).

## Renda

- `VDF003` é a renda domiciliar per capita em reais. É a renda do domicílio (`VDF002`) dividida pelo número de componentes (`VDC001`), arredondada para o real mais próximo (meio real sobe). A conta foi refeita para todos os moradores com renda, nos dois anos, sem nenhuma diferença. É mantida como variável original.
- Pensionistas, empregados domésticos e parentes destes ficam fora da conta e sem valor: cerca de 10 entrevistas de adultos em 2013 e 20 em 2019.
- Os valores são correntes, de julho de cada ano, sem correção de inflação. Os rendimentos que não vêm do trabalho têm julho como mês de referência (manual de 2013, p. 104; questionário de 2019, p. 12).
- Há 923 entrevistas com renda zero em 2013 e 1.192 em 2019. O dicionário de 2013 diz que a faixa começa em 1; os dados mostram zeros.
- **Zero falso em 2013**: os 16.839 domicílios sem entrevista trazem `VDF002` = 0, com `VDF003` e `VDC001` vazios. Não é renda zero. Ler `VDF002` só onde `V0015` = 01.
- **Faixas em salários mínimos**: `VDF004` só existe em 2019. Para ter a mesma medida nos dois anos, calcular as faixas a partir de `VDF002` e `VDC001`, **sem arredondar**: a pessoa passa de um limite quando `VDF002 > limite × salário mínimo × VDC001`. Os limites são 1/4, 1/2, 1, 2, 3 e 5; quem está exatamente no limite fica na faixa de baixo.

| Ano | Salário mínimo em julho | Fonte |
|---|---|---|
| 2013 | R$ 678 | Banco Central, SGS, [série 1619](https://api.bcb.gov.br/dados/serie/bcdata.sgs.1619/dados?formato=json&dataInicial=01/07/2013&dataFinal=31/07/2013) |
| 2019 | R$ 998 | Banco Central, SGS, [série 1619](https://api.bcb.gov.br/dados/serie/bcdata.sgs.1619/dados?formato=json&dataInicial=01/07/2019&dataFinal=31/07/2019) |

A faixa calculada assim é igual a `VDF004` em todos os 279.210 moradores com renda em 2019, entre eles as pessoas entrevistadas de 18 anos ou mais que têm renda. A conferência exige essa igualdade. Partir de `VDF003`, que está arredondada, erraria a faixa de 423 dessas pessoas em 2019; em 2013, mudaria a de 196. Em 2013 não há faixa oficial para comparar: a conta é a mesma, com R$ 678.

## Outras variáveis

- **Escolaridade**: `VDD004A` existe nos dois anos, com as mesmas sete categorias, padronizada para o ensino fundamental de nove anos. `VDD004`, no sistema de oito anos, só existe em 2013 e não é usada.
- **Sexo**: mesmos códigos; o rótulo mudou de "Masculino/Feminino" para "Homem/Mulher".
- **Cor ou raça**: mesmas categorias. "Ignorado" (9) aparece em menos de 10 entrevistas de pessoas com 18 anos ou mais em cada ano.
- **Região**: não existe pronta. Vem da UF, com a divisão da tabela 3 do Plano Amostral (p. 8).
- **Escolaridade em branco**: só em menores de 5 anos, como diz o dicionário.

## Quem respondeu

A entrevista individual deveria ser respondida pelo próprio selecionado, mas outra pessoa podia responder por ele. A regra `quem_respondeu`, no YAML, separa três situações. Contagens de 18 anos ou mais, sem peso:

| Situação | 2013 | 2019 |
|---|---|---|
| **Próprio** | 59.899 | 86.853 |
| **Outra pessoa**, identificada | 292 | 1.644 |
| **Indeterminado** | 11 | 34 |

**2013.** O questionário manda perguntar quem é o informante (`M003`) só se o selecionado tem deficiência intelectual (`G001` = 1; questionário, p. 9 e 22), e o manual só admite outra pessoa nesse caso (p. 162). A abertura do módulo M, porém, admite qualquer motivo de saúde, física ou mental (questionário, p. 22). Os dados não seguem a regra à risca:

| `G001`: deficiência intelectual | `M003` vazio | 1: o próprio | 2: outro morador | 3: não morador |
|---|---|---|---|---|
| 1: sim | **11** | 128 | 170 | 30 |
| 2: não | 59.655 | **116** | **76** | **16** |

- Em 208 entrevistas `M003` está preenchido sem deficiência intelectual, e 92 delas foram respondidas por outra pessoa. O preenchimento de `M003` vale mais do que `G001`: essas 92 contam como outra pessoa.
- Em 11, há deficiência intelectual e falta o informante: indeterminado.
- Nas 59.655 restantes a pergunta não foi feita. São contadas como respondidas pelo próprio, mas isso é uma **suposição** baseada no questionário, não um registro.

**2019.** `M00203` pergunta a todos se o selecionado está apto a responder, e `M00302`, só aos não aptos, quem é o informante (questionário, p. 28; manual, p. 234 e 235).

| `M00203`: apto | `M00302` vazio | 1: pessoa moradora | 2: não morador |
|---|---|---|---|
| 1: sim | 86.853 | 0 | 0 |
| 2: não | 0 | 1.074 | 570 |
| 9: ignorado | **29** | 0 | 0 |
| vazio | **4** | **1** | 0 |

- As 34 com aptidão ignorada ou vazia são indeterminadas. Uma delas tem `M00302` = 1, o que sugere outra pessoa, mas falta a resposta que abre essa pergunta, e "a pessoa moradora" não deixa claro quem é.
- Entre 15 e 17 anos há mais 32 respostas de outra pessoa e 1 indeterminada, fora da análise.

Os números de um ano não são comparáveis com os do outro, porque a regra mudou.

## Campos sem informação

- Em branco: não se aplica (quem não foi selecionado, por exemplo).
- Um ponto isolado: o mesmo significado, nas variáveis numéricas de 2013. Uma conversão direta para número falha ou gera erro.
- 9: "Ignorado", quando o dicionário prevê. Em `V0025A`, 9 é "Não aplicável".

## Tabelas

Geradas por `python -m src.conferir_variaveis --tabela`. Um teste avisa se ficarem diferentes do YAML. O texto é o do dicionário, inclusive com os erros de digitação do original.

### 2013

| Nome no projeto | Código | Quesito | Posição | Largura | Tipo | Texto no dicionário | Categorias ou faixa | Ausentes | Linha no dicionário | Linha no input |
|---|---|---|---|---|---|---|---|---|---|---|
| `uf` | `V0001` |  | 1 | 2 | categoria | Unidade da Federação | 27 códigos (ver YAML) |  | 5 | 11 |
| `estrato` | `V0024` |  | 3 | 7 | texto | Estrato |  |  | 32 | 12 |
| `upa` | `UPA_PNS` |  | 10 | 7 | texto | UPA |  |  | 33 | 13 |
| `domicilio` | `V0006_PNS` |  | 17 | 4 | texto | Número de ordem do domicílio na PNS |  |  | 34 | 14 |
| `tipo_entrevista` | `V0015` |  | 30 | 2 | categoria | Tipo de entrevista | 01 = TIPO A - Realizada; 02 = TIPO A - Fechada; 03 = TIPO A - Recusa; 04 = TIPO A - Outra; 05 = TIPO B - Em condições de ser habitada; 06 = TIPO B - Uso ocasional; 07 = TIPO B - Em construção ou reforma; 08 = TIPO B - Em ruínas; 09 = TIPO C - Demolida; 10 = TIPO C - Não foi encontrada; 11 = TIPO C - Não residencial; 12 = TIPO C - Fora do setor |  | 36 | 16 |
| `ano` | `V0020` |  | 32 | 4 | texto | Ano de referência |  |  | 48 | 17 |
| `selecionado` | `V0025` |  | 40 | 1 | categoria | Seleção do morador de 18 anos ou mais para responder o questionário individual | 0 = Não selecionada; 1 = Selecionada | 9 = Não aplicável | 57 | 21 |
| `morador` | `C00301` | C3 | 102 | 2 | texto | Número de ordem do morador |  |  | 250 | 71 |
| `condicao_domicilio` | `C004` | C4 | 104 | 2 | categoria | Condição no domicílio: | 19 códigos (ver YAML) |  | 251 | 72 |
| `sexo` | `C006` | C6 | 106 | 1 | categoria | Sexo | 1 = Masculino; 2 = Feminino |  | 270 | 73 |
| `idade` | `C008` | C8 | 115 | 3 | inteiro | Idade do morador na data de referência | 0 a 130 |  | 278 | 77 |
| `cor_raca` | `C009` | C9 | 118 | 1 | categoria | Cor ou raça | 1 = Branca; 2 = Preta; 3 = Amarela; 4 = Parda; 5 = Indígena | 9 = Ignorado | 279 | 78 |
| `escolaridade` | `VDD004A` |  | 1458 | 1 | categoria | Nível de instrução mais elevado alcançado (pessoas de 5 anos ou mais de idade) padronizado para o Ensino Fundamental - SISTEMA DE 9 ANOS | 1 = Sem instrução; 2 = Fundamental incompleto ou equivalente; 3 = Fundamental completo ou equivalente; 4 = Médio incompleto ou equivalente; 5 = Médio completo ou equivalente; 6 = Superior incompleto ou equivalente; 7 = Superior completo | branco = Não aplicável | 4078 | 1005 |
| `deficiencia_intelectual` | `G001` | G1 | 257 | 1 | categoria | _______tem deficiência intelectual? | 1 = Sim; 2 = Não |  | 522 | 142 |
| `entrevista_individual` | `M001` | M1 | 521 | 1 | categoria | Entrevista do adulto selecionado | 1 = Realizada; 2 = Recusa; 3 = Morador não encontrado | branco = Não aplicável | 1498 | 353 |
| `informante` | `M003` | M3 | 523 | 1 | categoria | O informante dessa parte foi? | 1 = O próprio selecionado; 2 = Outro morador do domicílio; 3 = Outra pessoa não moradora | branco = Não aplicável | 1506 | 355 |
| `freq_religiao` | `M019` | M19 | 551 | 1 | categoria | Nos últimos 12 meses, com que frequência o(a) Sr(a) compareceu a cultos ou atividades da sua religião ou de outra religião? (sem contar com situações como casamento, batizado, ou enterro) | 1 = Mais de uma vez por semana; 2 = Uma vez por semana; 3 = De 2 a 3 vezes por mês; 4 = Algumas vezes no ano; 5 = Uma vez no ano; 6 = Nenhuma vez | branco = Não aplicável | 1597 | 378 |
| `phq3_sono` | `N010` | N10 | 560 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas no sono, como dificuldade para adormecer, acordar frequentemente à noite ou dormir mais do que de costume? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos os dias | branco = Não aplicável | 1640 | 387 |
| `phq4_energia` | `N011` | N11 | 561 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas por não se sentir descansado(a) e disposto(a) durante o dia, sentindo-se cansado(a), sem ter energia? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos os dias | branco = Não aplicável | 1645 | 388 |
| `phq1_interesse` | `N012` | N12 | 562 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve pouco interesse ou não senitiu prazer em fazer as coisas? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos os dias | branco = Não aplicável | 1650 | 389 |
| `phq7_concentracao` | `N013` | N13 | 563 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas para se concentrar nas suas atividades habituais? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | branco = Não aplicável | 1655 | 390 |
| `phq5_apetite` | `N014` | N14 | 564 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas na alimentação, como ter falta de apetite ou comer muito mais do que de costume? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | branco = Não aplicável | 1660 | 391 |
| `phq8_movimento` | `N015` | N15 | 565 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve lentidão para se movimentar ou falar, ou ao contrário ficou muito agitado(a) ou inquieto(a)? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | branco = Não aplicável | 1665 | 392 |
| `phq2_humor` | `N016` | N16 | 566 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) se sentiu deprimido(a), “pra baixo” ou sem perspectiva? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | branco = Não aplicável | 1670 | 393 |
| `phq6_fracasso` | `N017` | N17 | 567 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) se sentiu mal consigo mesmo, se achando um fracasso ou achando que decepcionou sua família? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | branco = Não aplicável | 1675 | 394 |
| `phq9_morte` | `N018` | N18 | 568 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) pensou em se ferir de alguma maneira ou achou que seria melhor estar morto? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | branco = Não aplicável | 1680 | 395 |
| `peso_sem_calibracao` | `V0029` |  | 1377 | 14 | decimal, 8 casas | Peso do morador selecionado sem calibração |  |  | 4058 | 995 |
| `peso` | `V00291` |  | 1405 | 14 | decimal, 8 casas | Peso do morador selecionado com calibração |  |  | 4060 | 997 |
| `projecao` | `V00292` |  | 1428 | 17 | decimal, 8 casas | Projeção da população para moradores selecionados |  |  | 4062 | 999 |
| `pos_estrato` | `V00293` |  | 1448 | 5 | texto | Domínio de projeção para morador selecionado |  |  | 4064 | 1001 |
| `componentes_domicilio` | `VDC001` |  | 1453 | 2 | inteiro | Número de componentes do domicílio (exclusive as pessoas cuja condição na família era pensionista, empregado doméstico ou parente do empregado doméstico) | 1 a 30 | branco = Não aplicável | 4066 | 1002 |
| `renda_domiciliar` | `VDF002` |  | 1461 | 8 | inteiro | Rendimento domiciliar (exclusive o rendimento das pessoas cuja condição na unidade domiciliar era pensionista, empregado doméstico ou parente do empregado doméstico) | 1 a 99999999 | branco = Não aplicável | 4092 | 1008 |
| `renda_per_capita` | `VDF003` |  | 1469 | 8 | inteiro | Rendimento domiciliar per capita (exclusive o rendimento das pessoas cuja condição na unidade domiciliar era pensionista, empregado doméstico ou parente do empregado doméstico) | 1 a 99999999 | branco = Não aplicável | 4094 | 1009 |

### 2019

| Nome no projeto | Código | Quesito | Posição | Largura | Tipo | Texto no dicionário | Categorias ou faixa | Ausentes | Linha no dicionário | Linha no input |
|---|---|---|---|---|---|---|---|---|---|---|
| `uf` | `V0001` |  | 1 | 2 | categoria | Unidade da Federação | 27 códigos (ver YAML) |  | 6 | 11 |
| `estrato` | `V0024` |  | 3 | 7 | texto | Estrato |  |  | 33 | 12 |
| `upa` | `UPA_PNS` |  | 10 | 9 | texto | UPA |  |  | 34 | 13 |
| `domicilio` | `V0006_PNS` |  | 19 | 4 | texto | Número de ordem do domicílio na PNS |  |  | 35 | 14 |
| `tipo_entrevista` | `V0015` |  | 23 | 2 | categoria | Tipo da entrevista | 01 = Realizada; 02 = Domicilio Fechado; 03 = Recusa; 04 = Outro Motivo; 05 = Domicílio vago; 06 = Domicílio de uso ocasional; 07 = Domicílio coletivo ou improvisado; 08 = Domicílio em obras ou em ruínas; 09 = Domicilio demolido; 10 = Domicílio não encontrado; 11 = Unidade não residencial; 12 = Domicílio fora do setor |  | 36 | 15 |
| `ano` | `V0020` |  | 25 | 4 | texto | Ano de referência |  |  | 48 | 16 |
| `selecionado` | `V0025A` |  | 33 | 1 | categoria | Seleção do morador de 15 anos ou mais para responder o questionário individual | 0 = Não selecionado; 1 = Selecionado | 9 = Não aplicável | 57 | 20 |
| `morador` | `C00301` | C2 | 104 | 2 | texto | Número de ordem do morador | 1 a 30 | branco = Não aplicável | 278 | 70 |
| `condicao_domicilio` | `C004` | C4 | 106 | 2 | categoria | Condição no domicílio | 19 códigos (ver YAML) | branco = Não aplicável | 280 | 71 |
| `sexo` | `C006` | C6 | 108 | 1 | categoria | Sexo | 1 = Homem; 2 = Mulher | branco = Não aplicável | 300 | 72 |
| `idade` | `C008` | C8 | 117 | 3 | inteiro | Idade do morador na data de referência | 0 a 130 | branco = Não aplicável | 312 | 76 |
| `cor_raca` | `C009` | C9 | 120 | 1 | categoria | Cor ou raça | 1 = Branca; 2 = Preta; 3 = Amarela; 4 = Parda; 5 = Indígena | 9 = Ignorado; branco = Não aplicável | 314 | 77 |
| `escolaridade` | `VDD004A` |  | 1514 | 1 | categoria | Nível de instrução mais elevado alcançado (pessoas de 5 anos ou mais de idade) padronizado para o Ensino Fundamental - SISTEMA DE 9 ANOS | 1 = Sem instrução; 2 = Fundamental incompleto ou equivalente; 3 = Fundamental completo ou equivalente; 4 = Médio incompleto ou equivalente; 5 = Médio completo ou equivalente; 6 = Superior incompleto ou equivalente; 7 = Superior completo | branco = Não aplicável | 5163 | 1087 |
| `entrevista_individual` | `M001` | M1 | 527 | 1 | categoria | Entrevista do adulto selecionado | 1 = Realizada; 2 = Recusa; 3 = Morador não encontrado | 9 = Ignorado; branco = Não aplicável | 1824 | 380 |
| `apto_responder` | `M00203` | M2a | 529 | 1 | categoria | Morador selecionado está apto para responder? | 1 = Sim; 2 = Não | 9 = Ignorado; branco = Não aplicável | 1834 | 382 |
| `informante` | `M00302` | M3a | 530 | 1 | categoria | O informante desta parte é: | 1 = Pessoa moradora; 2 = Não morador | branco = Não aplicável | 1838 | 383 |
| `freq_religiao` | `M01901` | M19a | 556 | 1 | categoria | Nos últimos doze meses, com que frequência o(a) Sr(a) compareceu a atividades coletivas da sua religião ou de outra religião sem contar com situações como casamento, batizado, ou enterro) | 1 = Mais de uma vez por semana; 2 = Uma vez por semana; 3 = De 2 a 3 vezes por mês; 4 = Algumas vezes no ano; 5 = Uma vez no ano; 6 = Nenhuma vez | branco = Não aplicável | 1930 | 406 |
| `phq3_sono` | `N010` | N10 | 564 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas no sono, como dificuldade para adormecer, acordar frequentemente à noite ou dormir mais do que de costume? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 1976 | 414 |
| `phq4_energia` | `N011` | N11 | 565 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas por não se sentir descansado(a) e disposto(a) durante o dia, sentindo-se cansado(a), sem ter energia? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 1982 | 415 |
| `phq1_interesse` | `N012` | N12 | 566 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve pouco interesse ou não senitiu prazer em fazer as coisas? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 1988 | 416 |
| `phq7_concentracao` | `N013` | N13 | 567 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas para se concentrar nas suas atividades habituais? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 1994 | 417 |
| `phq5_apetite` | `N014` | N14 | 568 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve problemas na alimentação, como ter falta de apetite ou comer muito mais do que de costume? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 2000 | 418 |
| `phq8_movimento` | `N015` | N15 | 569 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) teve lentidão para se movimentar ou falar, ou ao contrário ficou muito agitado(a) ou inquieto(a)? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 2006 | 419 |
| `phq2_humor` | `N016` | N16 | 570 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) se sentiu deprimido(a), “pra baixo” ou sem perspectiva? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 2012 | 420 |
| `phq6_fracasso` | `N017` | N17 | 571 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) se sentiu mal consigo mesmo, se achando um fracasso ou achando que decepcionou sua família? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 2018 | 421 |
| `phq9_morte` | `N018` | N18 | 572 | 1 | categoria | Nas duas últimas semanas, com que frequência o(a) Sr(a) pensou em se ferir de alguma maneira ou achou que seria melhor estar morto? | 1 = Nenhum dia; 2 = Menos da metade dos dias; 3 = Mais da metade dos dias; 4 = Quase todos dias | 9 = Ignorado; branco = Não aplicável | 2024 | 422 |
| `peso_sem_calibracao` | `V0029` |  | 1381 | 14 | decimal, 8 casas | Peso do morador selecionado sem calibração |  |  | 5147 | 1074 |
| `peso` | `V00291` |  | 1426 | 14 | decimal, 8 casas | Peso do morador selecionado com calibração |  |  | 5150 | 1077 |
| `projecao` | `V00292` |  | 1466 | 17 | decimal, 8 casas | Projeção da população para moradores selecionados |  |  | 5153 | 1080 |
| `pos_estrato` | `V00293` |  | 1503 | 5 | texto | Domínio de projeção para morador selecionado |  |  | 5156 | 1083 |
| `componentes_domicilio` | `VDC001` |  | 1510 | 2 | inteiro | Número de componentes do domicílio (exclusive as pessoas cuja condição na família era pensionista, empregado doméstico ou parente do empregado doméstico) | 1 a 30 | branco = Não aplicável | 5159 | 1085 |
| `renda_domiciliar` | `VDF002` |  | 1519 | 8 | inteiro | Rendimento domiciliar (exclusive o rendimento das pessoas cuja condição na unidade domiciliar era pensionista, empregado doméstico ou parente do empregado doméstico) | 0 a 99999999 | branco = Não aplicável | 5190 | 1091 |
| `renda_per_capita` | `VDF003` |  | 1527 | 8 | inteiro | Rendimento domiciliar per capita (exclusive o rendimento das pessoas cuja condição na unidade domiciliar era pensionista, empregado doméstico ou parente do empregado doméstico) | 0 a 99999999 | branco = Não aplicável | 5192 | 1092 |
| `faixa_renda` | `VDF004` |  | 1535 | 1 | categoria | Faixa de rendimento domiciliar per capita (exclusive o rendimento das pessoas cuja condição na unidade domiciliar era pensionista, empregado doméstico ou parente do empregado doméstico) | 1 = Até ¼ salário mínimo; 2 = Mais de ¼ até ½ salário mínimo; 3 = Mais de ½ até 1 salário mínimo; 4 = Mais de 1 até 2 salários mínimos; 5 = Mais de 2 até 3 salários mínimos; 6 = Mais de 3 até 5 salários mínimos; 7 = Mais de 5 salários mínimos | branco = Não aplicável | 5194 | 1093 |

## O que não foi possível confirmar

- **Plano amostral de 2019**: não está entre os arquivos baixados. O uso de estrato, UPA e peso é o mesmo de 2013 segundo o dicionário e o pacote do IBGE, mas o cálculo detalhado do peso de 2019 não foi lido em documento próprio. O que se verificou é que a fórmula final da calibração fecha nos dados.
- **Como os estratos foram formados**: o Plano Amostral remete a outro texto (Freitas e colegas, 2014), que não li.
- **Como `VDD004A` foi construída**: o dicionário traz só o resultado.
