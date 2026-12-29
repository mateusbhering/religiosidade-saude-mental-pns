# Participação religiosa coletiva e sintomas depressivos no Brasil (PNS 2013 e 2019)

Pipeline em PySpark e Delta Lake, análise estatística com desenho amostral complexo e dashboard interativo sobre frequência a atividades religiosas coletivas e rastreio de sintomas depressivos nos microdados oficiais do IBGE.

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PySpark 4.1.1](https://img.shields.io/badge/PySpark-4.1.1-E25A1C?logo=apachespark&logoColor=white)
![Delta Lake 4.3.1](https://img.shields.io/badge/Delta_Lake-4.3.1-00ADD4?logo=deltalake&logoColor=white)
![Streamlit 1.69.0](https://img.shields.io/badge/Streamlit-1.69.0-FF4B4B?logo=streamlit&logoColor=white)

## A pergunta e por que importa

No Brasil, adultos que participam com mais frequência de atividades religiosas coletivas têm menos sintomas depressivos? Em quais grupos essa relação aparece — e em quais não há evidência?

Depressão e prática religiosa fazem parte da vida de muita gente no país. Como quem participa com frequência difere em idade, sexo, renda e escolaridade de quem vai pouco ou nunca vai, comparações diretas sem ajuste podem enganar. Este projeto analisa as edições de 2013 e 2019 da Pesquisa Nacional de Saúde (PNS/IBGE), respeitando pesos, estratos e unidades primárias de amostragem (UPAs), e apresenta resultados favoráveis, nulos e contrários com o mesmo destaque.

## Principais resultados

- **Sem ajuste, não há menor prevalência no total de adultos (18 anos ou mais, IC 95% entre parênteses):** comparando quem frequenta atividades religiosas coletivas pelo menos uma vez por semana com quem vai menos ou nunca vai, a razão de prevalência (RP) bruta de sintomas depressivos (PHQ-9 ≥ 10) é 0,99 (0,92 a 1,06) em 2019, sem evidência estatística de diferença, e 1,10 (1,00 a 1,21) em 2013, um sinal limítrofe de mais sintomas entre os frequentes (p = 0,049; o limite 1,00 está arredondado).
- **Com ajuste sociodemográfico, há menos sintomas entre os frequentes em 2019, mas não há evidência disso em 2013:** entre pessoas de mesma faixa etária, sexo, renda, escolaridade, cor ou raça e região, a RP ajustada é 0,89 (0,83 a 0,95) em 2019 e 0,98 (0,89 a 1,08) em 2013. Não testamos se os dois anos diferem entre si.
- **A associação com menos sintomas se concentra em quem tem 60 anos ou mais:** nessa faixa, a RP ajustada é 0,78 (0,64 a 0,95) em 2013 e 0,72 (0,63 a 0,83) em 2019. Só a de 2019 resiste à correção por comparações múltiplas (q < 0,001; em 2013, q = 0,105). Já entre 18 e 59 anos nenhuma faixa etária apresenta evidência de diferença após o ajuste, em nenhum dos dois anos.
- **Há resultados no sentido contrário na análise sem ajuste:** a RP bruta aponta mais sintomas entre os frequentes na região Norte em 2013, com 1,42 (1,15 a 1,75), e na menor faixa de renda (até ¼ salário mínimo) em 2019, com 1,37 (1,13 a 1,67), diferenças que, depois do ajuste, não resistem à correção por comparações múltiplas.
- **Os dados são transversais e mostram associação, nunca causa:** quem tem sintomas pode deixar de frequentar atividades fora de casa, o PHQ-9 é instrumento de rastreio (não diagnóstico clínico) e a pesquisa mede presença coletiva sem informar qual é a religião da pessoa.

![Participação religiosa semanal e sintomas depressivos no Brasil](resultados/graficos/01_panorama_principal.png)

## O que a literatura diz

Esta seção traz estudos de outros autores. Nada aqui é resultado deste projeto. Cada referência foi conferida na fonte ([detalhes](docs/referencias.md)).

### Evidências de associação positiva

- Uma meta-análise de 48 estudos longitudinais achou um efeito positivo, mas pequeno, da religiosidade e da espiritualidade sobre a saúde mental em geral: r = 0,08 (IC 95% 0,06 a 0,10) [1].
- Em 23 ensaios clínicos, terapias adaptadas à religião ou espiritualidade foram mais eficazes que o tratamento padrão (g = 0,52 ao final), em pacientes com forte vínculo religioso [2]. A qualidade média dos estudos foi considerada baixa pelos autores.
- Entre 89.708 enfermeiras dos EUA, ir a serviços religiosos uma vez por semana ou mais se associou a menos suicídios que nunca ir (razão de risco 0,16; IC 95% 0,06 a 0,46). Foram só 36 casos, e o estudo é observacional [3].
- Uma revisão brasileira conclui que mais envolvimento religioso costuma se associar a melhores indicadores de saúde mental [4].
- Na PNS 2019, idosos com participação infrequente tinham mais sintomas depressivos (RP ajustada 1,20; IC 95% 1,07 a 1,35) [5].
- Contexto, sem relação com os dados da PNS: entre 361 católicos praticantes, rezar o terço teve correlação fraca com sentir-se menos deprimido (r = 0,25). É só correlação, em amostra de conveniência [6].

### O outro lado

- O enfrentamento religioso negativo (como sentir-se abandonado ou punido por Deus) se associou a mais depressão (r = 0,17) e ansiedade (r = 0,26) durante a COVID-19 [7].
- Causalidade reversa: em uma coorte dos EUA, mulheres com depressão antes dos 18 anos tiveram mais chance de deixar de frequentar serviços religiosos (1,42 vez; IC 95% 1,19 a 1,70). Nos homens não houve associação [8].
- Acompanhando 8.146 adultos na Alemanha por 9 anos, quase não houve evidência de que a religião melhorasse depois a saúde mental da mesma pessoa [9].
- Em jovens de 10 a 24 anos, a importância dada à religião não se associou a sintomas depressivos (r = -0,02). Já o bem-estar espiritual se associou a menos sintomas (r = -0,15) [10].
- Na PNS 2019, jovens de 18 a 24 anos que participavam e que não participavam tinham quase a mesma prevalência (10,8% e 10,9%). Em 2013, a prevalência era maior entre os participantes (6,8% contra 4,8%) [11].

## Arquitetura

```mermaid
flowchart LR
    IBGE["IBGE (microdados 2013/2019, XLS e SAS)"] --> BRONZE["Bronze (Delta: pns_registros)"]
    BRONZE --> PRATA["Prata (Delta: entrevistas e PHQ-9)"]
    PRATA --> OURO_BASE["Ouro (Delta: base_analitica)"]
    OURO_BASE --> OURO_AN["Ouro (Delta: analise_* após precaução de sigilo)"]
    OURO_AN --> DASH["Dashboard Streamlit e gráficos PNG"]
```

- **Ingestão e conferência (`src/baixar_ibge.py`, `src/conferir_variaveis.py`):** baixa os arquivos apenas de servidores oficiais do IBGE, confere hashes SHA-256 em [`manifesto/downloads_ibge.json`](manifesto/downloads_ibge.json) e cruza [`config/variaveis.yaml`](config/variaveis.yaml) com os dicionários `.xls`, os scripts `input_*.sas` e os microdados.
- **Bronze (`bronze.pns_registros`):** armazena os 516.111 registros brutos dos dois anos em texto posicional intacto, com ano, URL, data do manifesto e hash do pacote original.
- **Prata (`prata.entrevistas`):** filtra as 151.048 entrevistas individuais realizadas, converte tipos, identifica quem respondeu e calcula os nove itens do PHQ-9 na escala de 0 a 3; qualquer código fora do dicionário interrompe a execução.
- **Ouro (`ouro.base_analitica` e `ouro.analise_*`):** deriva faixas padronizadas, mantém toda a amostra para preservar estratos e UPAs, executa a inferência estatística em Python e aplica a precaução de sigilo antes de gravar as tabelas finais em Delta Lake e em [`resultados/`](resultados/).
- **Consumo sem Spark (`src/graficos.py` e `app.py`):** os gráficos e o dashboard leem somente as tabelas publicadas `ouro.analise_*` e `ouro.categorias` direto dos arquivos Delta via `deltalake`, sem iniciar JVM nem recalcular microdados.

## Dados e método

- **Amostra e população:** microdados da PNS 2013 (versão de 25/08/2020, já recalibrada com a projeção populacional revisada em 2018) e da PNS 2019 (versão de 25/05/2022). Entram na análise adultos de **18 anos ou mais** com entrevista individual realizada: **60.202 pessoas** em 2013 (representando **145.572.210** habitantes, em **575 estratos** e **6.055 UPAs**) e **88.531 pessoas** em 2019 (representando **159.171.311** habitantes, em **574 estratos** e **8.027 UPAs**). As 2.315 entrevistas de 15 a 17 anos de 2019 continuam na base com `na_analise = false` para não descartar áreas do desenho amostral.
- **Participação religiosa coletiva:** frequência nos últimos 12 meses a cultos ou atividades religiosas coletivas, sem contar casamentos, batizados ou enterros (`M019` em 2013; `M01901` em 2019). No corte principal, fixado antes de cruzar com os sintomas, **frequente** é ir pelo menos uma vez por semana; **infrequente** reúne quem vai até 2 a 3 vezes por mês ou nunca vai. Cortes alternativos (`≥ 2 a 3 vezes por mês`, `≥ 1 vez no ano` e as seis categorias originais) também são reportados em [`resultados/resumo.md`](resultados/resumo.md).
- **Sintomas depressivos (PHQ-9):** soma dos itens `N010` a `N018` (0 a 27 pontos). O corte de **10 pontos ou mais** indica sintomas depressivos relevantes nas duas últimas semanas — é um rastreio populacional, não um diagnóstico clínico. No total de adultos, a prevalência estimada (em %) é 7,9 (7,5 a 8,3) em 2013 e 10,8 (10,4 a 11,2) em 2019. A pontuação média do PHQ-9 também é analisada.
- **Inferência sob amostragem complexa (`src/desenho.py`):** estimativas ponderadas por `V00291`, com variância por **linearização de Taylor** considerando estratos (`V0024`), UPAs (`UPA_PNS`) e pós-estratificação (`V00293`). Subgrupos são estimados como domínios. Os erros-padrão foram validados contra o pacote `svy` e por bootstrap de Rao-Wu com 2.000 réplicas ([`resultados/validacao_desenho.csv`](resultados/validacao_desenho.csv)).
- **Ajuste e comparações múltiplas (`src/analise.py`):** as razões de prevalência (RP) ajustadas vêm de regressão de Poisson ponderada com faixa etária, sexo, renda domiciliar per capita (7 faixas em salários mínimos, calculadas sem arredondamento intermediário), escolaridade (4 grupos), cor ou raça e grande região. A diferença da associação entre idades é avaliada por teste de Wald conjunto (F de Korn e Graubard). Nos 54 testes da família principal (27 subgrupos nos dois anos), aplica-se a correção de **Benjamini-Hochberg** (valor *q*).
- **Precaução de sigilo (`src/sigilo.py`):** é uma proteção parcial, não uma garantia. Nas tabelas `analise_*`, cada parte publicada e a diferença direta entre duas partes, uma dentro da outra, têm ao menos 10 pessoas, e as contagens saem à dezena. A regra não cobre contas que combinam três ou mais números, e os microdados do IBGE já são públicos e sem nomes. O que ela cobre e o que não cobre está em [`docs/analise.md`](docs/analise.md#sigilo). Os outros detalhes do método estão no mesmo documento, em [`docs/variaveis.md`](docs/variaveis.md) e em [`docs/comparabilidade_religiao.md`](docs/comparabilidade_religiao.md).

## Dashboard

![Captura do dashboard em Streamlit](docs/imagens/dashboard.png)

O dashboard permite filtrar ano, grupo e forma de agrupar a frequência.

## Como rodar

### Requisitos

- **Java 17 ou 21** instalado (`java -version`), necessário para executar o PySpark localmente.
- **Python 3** qualquer disponível no sistema (usado apenas para inicializar o `uv 0.14.0` em `.tools/`; o script baixa o **Python 3.12.16** de `.python-version` para dentro do projeto).
- **Acesso à internet** para baixar os pacotes, os JARs do Delta Lake (em `.ivy2/` na primeira execução) e os arquivos oficiais do IBGE.
- Nada é instalado fora da pasta do repositório.

### Passo a passo

1. Prepare o ambiente isolado do projeto:

```bash
bash scripts/preparar_ambiente.sh
```

2. Execute o pipeline completo (download e conferência do IBGE, validação das variáveis, camadas bronze/prata/ouro em Delta Lake, análise estatística com a precaução de sigilo e geração dos gráficos PNG):

```bash
.venv/bin/python -m src.pipeline
```

3. Rode a suíte de testes automatizados:

```bash
.venv/bin/python -m pytest
```

4. Inicie o dashboard interativo (lê apenas as tabelas publicadas da camada `ouro`, sem precisar de Spark ou Java):

```bash
.venv/bin/streamlit run app.py
```

### Comandos individuais (opcionais)

Com os dados e camadas já gerados, cada etapa pode ser executada separadamente:

```bash
.venv/bin/python -m src.baixar_ibge          # confere ou baixa os arquivos oficiais do IBGE
.venv/bin/python -m src.conferir_variaveis   # valida config/variaveis.yaml contra XLS, SAS e microdados
.venv/bin/python -m src.analise              # recalcula tabelas analise_*, CSVs e resultados/resumo.md
.venv/bin/python -m src.graficos             # regera os 6 gráficos em resultados/graficos/ (sem Spark)
.venv/bin/python -m src.validar_desenho      # valida erros-padrão com svy e bootstrap de 2.000 réplicas
.venv/bin/python -m src.investigar_idosos    # verifica o ajuste por variáveis de saúde em idosos (2019)
```

## Limitações e o que não dá para concluir

- **Associação não é causa (causalidade reversa):** a PNS fotografa cada entrevistado em um único momento. Sintomas depressivos podem reduzir a energia, o interesse e a disposição para sair de casa e levar a pessoa a deixar de frequentar atividades coletivas. O desenho transversal não separa os dois sentidos.
- **Convivência comunitária misturada à prática religiosa:** a pergunta mede presença em atividades coletivas. Estar em grupo oferece rotina, apoio social e rede de contato; os dados não isolam o componente religioso do convívio comunitário.
- **Sem informação sobre religião específica:** a PNS não pergunta a religião ou denominação do morador nem mede oração ou práticas individuais. Nenhum resultado se aplica a uma religião em particular.
- **Condições de saúde e informante substituto nos idosos:** parte da associação em 60 anos ou mais pode refletir limitações físicas de quem não consegue sair de casa. Em 2019, ao restringir a análise a quem respondeu por si mesmo, a RP bruta nessa faixa passa de 0,81 (0,71 a 0,93) para 0,89 (0,77 a 1,03) — já sem evidência estatística de diferença — e a RP ajustada passa de 0,72 (0,63 a 0,83) para 0,77 (0,67 a 0,89).
- **PHQ-9 é rastreio, não diagnóstico:** atingir 10 ou mais pontos indica sintomas relevantes nas duas últimas semanas, mas não substitui avaliação clínica.
- **"Sem evidência de diferença" não significa igualdade:** um intervalo de confiança que inclui 1 indica que os dados não permitem afirmar diferença estatística naquele recorte, não que os grupos sejam idênticos. Quando um limite aparece como 1,00, ele está arredondado: quem decide é o valor de p, calculado antes de arredondar.
- **2013 e 2019 não medem tendência temporal:** a redação da pergunta mudou de "cultos ou atividades" (2013) para "atividades coletivas" (2019), além de ajustes na introdução do módulo de sintomas. Por isso cada ano é estimado em separado.

## Estrutura de pastas

```text
.
├── README.md                       # Vitrine do projeto, resultados principais e instruções
├── RELATORIO.md                    # Síntese analítica em linguagem simples
├── APRENDA.md                      # Guia didático (Python, SQL e Spark) e perguntas de entrevista
├── PLANO.md                        # Plano de trabalho e especificação das etapas
├── DECISOES.md                     # Registro de decisões técnicas, estatísticas e de dados
├── app.py                          # Dashboard Streamlit (lê somente tabelas ouro publicadas)
├── requirements.in                 # Dependências diretas com versões fixadas
├── requirements.txt                # Dependências completas compiladas com uv
├── pytest.ini                      # Configuração do pytest
├── config/
│   ├── config.yaml                 # Caminhos relativos, esquemas Delta e parâmetros do Spark
│   ├── fontes_ibge.yaml            # Endereços oficiais dos arquivos da PNS no IBGE
│   ├── variaveis.yaml              # Posições, larguras, categorias e regras de derivação
│   └── analise.yaml                # Plano pré-especificado da análise e dados da literatura
├── manifesto/
│   └── downloads_ibge.json         # Datas, tamanhos e hashes SHA-256 dos arquivos do IBGE
├── scripts/
│   └── preparar_ambiente.sh        # Cria ambiente isolado com uv e Python 3.12 na pasta
├── src/
│   ├── pipeline.py                 # Orquestração completa: download, camadas, análise e gráficos
│   ├── baixar_ibge.py              # Download seguro e verificação SHA-256
│   ├── conferir_variaveis.py       # Conferência entre YAML, dicionário XLS, input SAS e dados
│   ├── config.py                   # Leitura de config/config.yaml e suporte a PNS_CONFIG
│   ├── sessao_spark.py             # SparkSession local com Delta Lake e catálogo Hive/Derby
│   ├── tabelas.py                  # Gravação/leitura via Spark e leitura direta via deltalake
│   ├── colunas.py                  # Expressões PySpark de recorte posicional e tradução estrita
│   ├── bronze.py                   # Camada bronze: registros brutos e metadados do manifesto
│   ├── prata.py                    # Camada prata: entrevistas individuais limpas e PHQ-9
│   ├── ouro.py                     # Camada ouro: base analítica, faixas e ordem de categorias
│   ├── contagens.py                # Conciliação de contagens entre bronze, prata e ouro
│   ├── desenho.py                  # Linearização de Taylor, Poisson ponderada, Wald e BH
│   ├── analise.py                  # Estimação nos subgrupos, sensibilidades e literatura
│   ├── sigilo.py                   # Precaução parcial: supressão, arredondamento e conferência de pares
│   ├── resumo.py                   # Geração automática de resultados/resumo.md
│   ├── validar_desenho.py          # Validação com pacote svy e bootstrap de 2.000 réplicas
│   ├── investigar_idosos.py        # Verificação complementar de variáveis de saúde em idosos
│   ├── graficos.py                 # Geração dos seis gráficos PNG a partir da camada ouro
│   └── dashboard_dados.py          # Camada de dados e gráficos do dashboard Streamlit
├── docs/
│   ├── variaveis.md                # Dicionário comentado das variáveis e desenho amostral
│   ├── comparabilidade_religiao.md # Comparação metodológica da pergunta entre 2013 e 2019
│   ├── camadas.md                  # Especificação das tabelas bronze, prata e ouro
│   ├── analise.md                  # Método estatístico, validação, literatura e sigilo
│   └── referencias.md              # Conferência das referências bibliográficas externas
├── resultados/
│   ├── resumo.md                   # Resumo numérico completo gerado pelo código
│   ├── contagens.csv               # Contagens por camada e ano
│   ├── analise_prevalencia.csv     # Prevalências e médias do PHQ-9 com IC 95% e precisão
│   ├── analise_associacao.csv      # Diferenças e razões de prevalência brutas e ajustadas
│   ├── analise_testes.csv          # Testes conjuntos de Wald (interação e categorias)
│   ├── analise_comparacoes.csv     # Contagem de testes por família e correção q < 0,05
│   ├── analise_sensibilidade.csv   # Síntese das repetições de sensibilidade
│   ├── analise_literatura.csv      # Comparação com estimativas publicadas na PNS
│   ├── validacao_desenho.csv       # Comparação de erros-padrão (svy e bootstrap)
│   ├── investigacao_idosos.csv     # Ajuste sequencial por saúde nos idosos de 2019
│   └── graficos/                   # Seis gráficos estáticos em PNG (01 a 06)
├── tests/                          # Suíte pytest de ponta a ponta
└── data/                           # Criada localmente (ignorada pelo Git): brutos e tabelas Delta
```

## Referências

1. Garssen B, Visser A, Pool G. Does spirituality or religion positively affect mental health? Meta-analysis of longitudinal studies. *Int J Psychol Relig*. 2021;31(1):4-20. [doi:10.1080/10508619.2020.1729570](https://doi.org/10.1080/10508619.2020.1729570)
2. Bouwhuis-Van Keulen AJ, Koelen J, Eurelings-Bontekoe L, Hoekstra-Oomen C, Glas G. The evaluation of religious and spirituality-based therapy compared to standard treatment in mental health care: a multi-level meta-analysis of randomized controlled trials. *Psychother Res*. 2024;34(3):339-352. [doi:10.1080/10503307.2023.2241626](https://doi.org/10.1080/10503307.2023.2241626)
3. VanderWeele TJ, Li S, Tsai AC, Kawachi I. Association between religious service attendance and lower suicide rates among US women. *JAMA Psychiatry*. 2016;73(8):845-851. [doi:10.1001/jamapsychiatry.2016.1243](https://doi.org/10.1001/jamapsychiatry.2016.1243)
4. Moreira-Almeida A, Lotufo Neto F, Koenig HG. Religiousness and mental health: a review. *Rev Bras Psiquiatr*. 2006;28(3):242-250. [doi:10.1590/S1516-44462006005000006](https://doi.org/10.1590/S1516-44462006005000006)
5. Trevisan FK, Silva RH, Reis SFA, Giehl MWC. Prevalence of depressive symptoms and associated factors in Brazilian older adults: 2019 Brazilian National Health Survey. *Cad Saude Publica*. 2024;40(12):e00006124. [doi:10.1590/0102-311XEN006124](https://doi.org/10.1590/0102-311XEN006124)
6. Oviedo L, Seryczyńska B, Jelińska M, Roszak P, Torralba J, Bruno AMA. Is the Rosary still relevant? Exploring its impact on mental health and well-being: a multinational study. *J Relig Health*. 2025;64(2):1173-1194. [doi:10.1007/s10943-025-02265-y](https://doi.org/10.1007/s10943-025-02265-y)
7. Pankowski D, Wytrychiewicz-Pankowska K. Turning to religion during COVID-19 (Part II): a systematic review, meta-analysis and meta-regression of studies on the relationship between religious coping and mental health throughout COVID-19. *J Relig Health*. 2023;62(1):544-584. [doi:10.1007/s10943-022-01720-4](https://doi.org/10.1007/s10943-022-01720-4)
8. Maselko J, Hayward RD, Hanlon A, Buka S, Meador K. Religious service attendance and major depression: a case of reverse causality? *Am J Epidemiol*. 2012;175(6):576-583. [doi:10.1093/aje/kwr349](https://doi.org/10.1093/aje/kwr349)
9. Prati G. Is religion beneficial for mental health? A 9-year longitudinal study. *Int J Clin Health Psychol*. 2024;24(3):100491. [doi:10.1016/j.ijchp.2024.100491](https://doi.org/10.1016/j.ijchp.2024.100491)
10. Aggarwal S, Wright J, Morgan A, Patton G, Reavley N. Religiosity and spirituality in the prevention and management of depression and anxiety in young people: a systematic review and meta-analysis. *BMC Psychiatry*. 2023;23:729. [doi:10.1186/s12888-023-05091-2](https://doi.org/10.1186/s12888-023-05091-2)
11. Oliveira BLCA, Soares FA, Aquino PS, Pinheiro PNC, Alves GS, Pinheiro AKB. Prevalência de sintomas depressivos entre adultos jovens no Brasil: resultados da Pesquisa Nacional de Saúde 2013 e 2019. *Rev Bras Epidemiol*. 2024;27:e240045. [doi:10.1590/1980-549720240045.2](https://doi.org/10.1590/1980-549720240045.2)
12. IBGE. Pesquisa Nacional de Saúde 2019: manual de entrevista de saúde (pergunta M19a, p. 242). Rio de Janeiro, 2021. [PDF](https://biblioteca.ibge.gov.br/visualizacao/instrumentos_de_coleta/doc5591.pdf)
13. IBGE. Microdados da Pesquisa Nacional de Saúde, 2013 e 2019. [ftp.ibge.gov.br/PNS](https://ftp.ibge.gov.br/PNS/)

## Autor

**Mateus Bhering** — [https://mateusbhering.github.io/](https://mateusbhering.github.io/)
