# Camadas de dados

```bash
.venv/bin/python -m src.pipeline
```

O comando baixa ou confere os arquivos do IBGE, confere as variáveis e gera as três camadas e a análise. Pode ser repetido: cada tabela é substituída por inteiro. As contagens ficam em [`resultados/contagens.csv`](../resultados/contagens.csv).

| Tabela | Uma linha por | Conteúdo |
|---|---|---|
| `bronze.pns_registros` | registro do arquivo do IBGE | o registro bruto, sem recorte, com ano e origem |
| `prata.entrevistas` | entrevista individual realizada | variáveis limpas, PHQ-9 e quem respondeu |
| `ouro.base_analitica` | entrevista individual realizada | variáveis de análise e desenho amostral |
| `ouro.categorias` | valor de cada variável de texto | ordem certa e texto para exibir |
| `ouro.contagens` | medida, por camada e ano | o mesmo que `resultados/contagens.csv` |
| `ouro.analise_*` | estimativa | resultados da análise, já com a [precaução de sigilo](analise.md#sigilo). `python -m src.analise` refaz só esta parte ([colunas](analise.md#tabelas)) |

As definições (posições, códigos, faixas, agrupamentos) estão em [`config/variaveis.yaml`](../config/variaveis.yaml), e os motivos, em [`DECISOES.md`](../DECISOES.md).

## `ouro.base_analitica`

| Coluna | O que é |
|---|---|
| `id_pessoa` | chave única: ano, UPA, domicílio e morador |
| `ano` | 2013 ou 2019 |
| `estrato`, `upa` | desenho amostral. Só valem dentro do mesmo ano |
| `peso` | peso calibrado do morador selecionado |
| `peso_sem_calibracao`, `pos_estrato`, `projecao` | para refazer a pós-estratificação, como o pacote PNSIBGE |
| `na_analise` | verdadeiro para quem tem 18 anos ou mais |
| `idade`, `faixa_etaria` | idade em anos e em faixas |
| `sexo`, `cor_raca`, `uf`, `regiao` | textos do IBGE. `cor_raca` é nula quando ignorada |
| `escolaridade`, `escolaridade_grupo` | sete níveis e quatro grupos |
| `renda_per_capita` | em reais de julho do ano, arredondada pelo IBGE |
| `faixa_renda` | em salários mínimos, calculada sem arredondar. Nula para quem não entra na renda do domicílio |
| `freq_religiao` | as seis respostas originais |
| `participacao_principal`, `participacao_alternativo` | `frequente` ou `infrequente`: semanal, ou 2 a 3 vezes por mês |
| `participacao_alguma_vez` | `participa` ou `nao_participa` |
| `phq9_total`, `sintomas_depressivos` | 0 a 27; verdadeiro a partir de 10 |
| `quem_respondeu` | `proprio`, `outra_pessoa` ou `indeterminado` |

Os nove itens do PHQ-9 ficam na prata, já em pontos de 0 a 3.

**Como usar na análise**

- Não apague linhas antes de calcular o erro-padrão. Trate `na_analise` e os subgrupos como domínios.
- Calcule cada ano em separado. Os códigos de estrato se repetem entre os anos.
- Para comparar com o estudo de jovens em 2019, use `quem_respondeu = 'proprio'`: são exatamente as pessoas com `M00203` = 1.

## Como ler sem Spark

```python
from src.config import carregar_config
from src.tabelas import ler_sem_spark

base = ler_sem_spark(carregar_config(), "ouro", "base_analitica")
```

O dashboard deve usar esta função: ela não precisa de Java nem do catálogo local (Derby), que só aceita um processo por vez. A ordem das linhas não é garantida.

## No Databricks

O pipeline ainda não foi executado lá. O que foi preparado:

- os caminhos e os nomes dos esquemas vêm da configuração. Copie `config/config.yaml`, troque os valores (`workspace.bronze`, por exemplo) e aponte `PNS_CONFIG` para a cópia;
- o notebook só precisa chamar `src.pipeline.executar(spark, config, conteudo)`, com os arquivos do IBGE já enviados. A função confere as regras, as chaves, os pesos e o desenho antes de gravar. Depois, `src.analise.executar(spark, config)` faz a análise;
- `ler_sem_spark` vale só para a execução local. Lá, use `spark.table`.

## Recomeçar

Cada execução guarda as versões antigas das tabelas, como é próprio do Delta. Para liberar espaço, apague `data/warehouse` **e** `data/metastore_db` e rode o pipeline de novo.
