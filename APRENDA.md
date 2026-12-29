# Aprenda com este projeto: Python, SQL, Spark e estatística amostral

Este guia explica, passo a passo, como o projeto sai de arquivos de texto brutos do IBGE e chega a tabelas auditadas, gráficos e um dashboard interativo. Ele foi escrito para quem está começando em **Python**, **SQL** e **PySpark**.

---

## Visão geral: quem faz o quê?

Quatro ferramentas dividem o trabalho no projeto:

- **Python** organiza a configuração, baixa e confere os arquivos, aplica as fórmulas estatísticas do desenho amostral e roda os testes automatizados.
- **PySpark** lê e transforma centenas de milhares de linhas em paralelo sobre a máquina virtual do Java (JVM).
- **Delta Lake** grava as tabelas em disco (em arquivos Parquet acompanhados da pasta `_delta_log`), garantindo que uma tabela nunca fique gravada pela metade.
- **SQL** permite consultar essas tabelas declarando *o que* você quer ver (`SELECT`, `WHERE`, `GROUP BY`, `JOIN`), sem precisar escrever laços `for`.

Como rodar qualquer consulta SQL deste guia no terminal (com o pipeline já executado):

```bash
.venv/bin/python - <<'PY'
from src.sessao_spark import obter_spark

spark = obter_spark()
spark.sql("""
    SELECT ano, COUNT(*) AS registros
    FROM bronze.pns_registros
    GROUP BY ano
    ORDER BY ano
""").show(truncate=False)
spark.stop()
PY
```

O terminal entrega ao Python tudo o que está entre `<<'PY'` e a linha `PY` (isso se chama *heredoc*). As aspas em `'PY'` impedem o terminal de mexer no texto, e as aspas triplas `"""` deixam a consulta ocupar várias linhas. Para testar outra, troque só o que está entre as aspas triplas: funciona também com consultas que têm aspas simples, como `WHERE a.amostra = 'principal'`.

---

## Etapa 1 — Configuração e download seguro

### Por que usar arquivos YAML?

Em vez de espalhar endereços e nomes de pastas dentro do código Python, o projeto guarda tudo na pasta `config/` (`config.yaml`, `fontes_ibge.yaml`, `variaveis.yaml` e `analise.yaml`). Em [`src/config.py`](src/config.py), a função `carregar_config` transforma caminhos relativos em objetos `Path` a partir da raiz do projeto:

```python
def carregar_config(arquivo=None):
    """Lê a configuração e devolve um dicionário.

    O arquivo é, nesta ordem: o argumento, a variável de ambiente PNS_CONFIG
    ou config/config.yaml. Os itens de `caminhos` viram objetos Path absolutos.
    """
    arquivo = RAIZ / (arquivo or os.environ.get("PNS_CONFIG") or CONFIG_PADRAO)
    config = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
    # RAIZ / caminho mantém o caminho como está quando ele já é absoluto.
    config["caminhos"] = {
        nome: RAIZ / caminho for nome, caminho in config["caminhos"].items()
    }
    return config
```

Isso permite rodar o mesmo código em outra máquina (ou no Databricks) trocando apenas a variável de ambiente `PNS_CONFIG`.

### Integridade com SHA-256

Em [`src/baixar_ibge.py`](src/baixar_ibge.py), o programa só aceita endereços `https` oficiais do IBGE, baixa primeiro para um arquivo `.parcial` e calcula a impressão digital (**hash SHA-256**) do arquivo:

```python
def calcular_sha256(arquivo):
    with open(arquivo, "rb") as conteudo:
        return hashlib.file_digest(conteudo, "sha256").hexdigest()
```

Se um único byte mudar em relação ao que está registrado em [`manifesto/downloads_ibge.json`](manifesto/downloads_ibge.json), o programa para e avisa.

---

## Etapa 2 — Conferência de arquivos posicionais

Os microdados da PNS não são arquivos CSV separados por vírgulas. São **arquivos de largura fixa**: cada linha tem exatamente 1.484 caracteres em 2013 e 1.548 em 2019. Para saber onde começa e termina cada variável, precisamos olhar o dicionário (`.xls`) e o script de leitura (`input_*.sas`) do IBGE.

Se errarmos uma posição no YAML, o programa leria a coluna vizinha sem dar erro de sintaxe. Por isso [`src/conferir_variaveis.py`](src/conferir_variaveis.py) compara o YAML contra o dicionário, o arquivo SAS e todas as linhas dos microdados antes de o Spark entrar em ação:

```python
def recortar(linha, var):
    """Extrai o valor de uma variável; devolve "" quando não há informação."""
    valor = linha[var["posicao"] - 1 : var["posicao"] - 1 + var["largura"]].strip()
    return "" if valor in MARCAS_VAZIO else valor
```

Repare em dois detalhes importantes para iniciantes:

1. **Índice zero em Python:** o dicionário do IBGE conta a primeira coluna como posição `1`, mas strings em Python começam no índice `0` — por isso subtraímos `1` (`var["posicao"] - 1`).
2. **Ponto isolado como vazio:** em 2013, campos numéricos sem resposta trazem `"."` (convenção do SAS). `MARCAS_VAZIO` trata `""` e `"."` da mesma forma.

---

## Etapa 3 — Camada Bronze: o dado bruto preservado

Na **arquitetura medalhão** (Bronze → Prata → Ouro), a camada **Bronze** guarda o dado exatamente como veio da fonte, acrescentando apenas metadados de rastreabilidade. Em [`src/bronze.py`](src/bronze.py):

```python
            spark.read.option("lineSep", "\r\n")
            .text(str(config["caminhos"]["brutos"] / arquivo))
            .select(
                F.lit(numero).alias("ano"),
                F.col("value").alias("registro"),
                F.lit(arquivo).alias("arquivo"),
                *(F.lit(origem[campo]).alias(campo) for campo in ("url", "baixado_em")),
                F.lit(origem["sha256"]).alias("sha256_zip"),
            )
```

- `spark.read.text(...)` cria um DataFrame com uma coluna chamada `value` contendo a linha inteira.
- `F.lit(...)` cria uma coluna com valor constante (por exemplo, o ano `2013` ou `2019` e o hash do zip).
- Se amanhã precisarmos de uma variável nova do questionário, não é preciso baixar nem reimportar o texto bruto: basta recriar a Prata a partir da Bronze.

### Consultando a Bronze com SQL

```sql
SELECT
    ano,
    COUNT(*) AS registros,
    MIN(LENGTH(registro)) AS menor_largura,
    MAX(LENGTH(registro)) AS maior_largura
FROM bronze.pns_registros
GROUP BY ano
ORDER BY ano
```

Saída real da consulta:

```text
+----+---------+-------------+-------------+
|ano |registros|menor_largura|maior_largura|
+----+---------+-------------+-------------+
|2013|222385   |1484         |1484         |
|2019|293726   |1548         |1548         |
+----+---------+-------------+-------------+
```

`MIN` igual a `MAX` confirma que nenhuma linha veio quebrada ou truncada.

---

## Etapa 4 — Camada Prata: limpeza, tipos e PHQ-9

O arquivo bruto mistura domicílios fechados, moradores não sorteados e o morador sorteado para responder ao questionário individual. A camada **Prata** ([`src/prata.py`](src/prata.py) e [`src/colunas.py`](src/colunas.py)) filtra apenas as entrevistas individuais realizadas (`selecionado == "1"` e `entrevista_individual == "1"`), recorta as colunas e traduz códigos em nomes legíveis.

Veja como [`src/colunas.py`](src/colunas.py) recorta o texto no Spark:

```python
def recortar(var, marcas_vazio):
    """Recorta uma variável do registro bruto, como texto; nulo se não há informação."""
    texto = F.trim(F.substring("registro", var["posicao"], var["largura"]))
    return F.when(~texto.isin(marcas_vazio), texto)
```

Ao contrário do fatiamento em Python, `F.substring` no Spark (assim como em SQL) começa na posição `1`, exatamente como no dicionário do IBGE.

Logo depois, `traduzir` troca códigos por categorias ou pontos. Se aparecer um código que não existe no dicionário, ela **não** devolve `None` em silêncio — ela interrompe o pipeline com `F.raise_error`:

```python
    tipo = "string" if isinstance(next(iter(mapa.values())), str) else "int"
    erro = F.raise_error(F.concat(F.lit(f"{nome}: valor não previsto: "), coluna))
    return resultado.otherwise(erro.cast(tipo))
```

Na PNS, os nove itens do PHQ-9 (`N010` a `N018`) são codificados de `1` a `4`, mas a escala original do PHQ-9 vai de `0` a `3` (total de 0 a 27). Depois de converter cada item para `0..3`, [`src/prata.py`](src/prata.py) soma os nove itens e marca o corte de rastreio (`>= 10`, que indica sintomas recentes, não diagnóstico clínico):

```python
    # A soma é nula se faltar algum item: nenhum total é calculado pela metade.
    return limpas.withColumn(
        "phq9_total", reduce(add, (F.col(item) for item in phq9["itens"]))
    ).withColumn("sintomas_depressivos", F.col("phq9_total") >= phq9["corte"])
```

### Consultando a Prata com SQL

```sql
SELECT
    ano,
    COUNT(*) AS entrevistas,
    MIN(phq9_total) AS phq9_min,
    MAX(phq9_total) AS phq9_max,
    COUNT_IF(phq9_total IS NULL) AS sem_phq9
FROM prata.entrevistas
GROUP BY ano
ORDER BY ano
```

Saída real da consulta:

```text
+----+-----------+--------+--------+--------+
|ano |entrevistas|phq9_min|phq9_max|sem_phq9|
+----+-----------+--------+--------+--------+
|2013|60202      |0       |27      |0       |
|2019|90846      |0       |27      |0       |
+----+-----------+--------+--------+--------+
```

Se alguém tivesse somado os códigos `1` a `4` sem subtrair `1`, o mínimo seria `9` e o máximo `36`. A consulta mostra que todas as 151.048 entrevistas têm pontuação válida entre `0` e `27`.

---

## Etapa 5 — Camada Ouro e Delta Lake

A camada **Ouro** ([`src/ouro.py`](src/ouro.py)) prepara `ouro.base_analitica` com as faixas etárias, regiões, agrupamentos de escolaridade, cortes de frequência religiosa e faixas de renda.

Um exemplo de cuidado numérico está em `_faixa_renda` ([`src/ouro.py`](src/ouro.py)): em 2013 o IBGE não publicou a faixa de renda em salários mínimos (`VDF004`), e a renda per capita pronta (`VDF003`) já vem arredondada para reais inteiros. É esse arredondamento prévio que atrapalha: classificar a partir de `VDF003` erraria a faixa de 423 adultos em 2019, mesmo sem fazer divisão nenhuma. A solução parte da renda total do domicílio (`VDF002`), que não foi arredondada na divisão, e multiplica o limite pelo número de componentes:

```python
def _faixa_renda(regras, rotulos):
    """Faixa em salários mínimos, pela mesma conta nos dois anos.

    Multiplica o limite em vez de dividir a renda, para não arredondar nada.
    """
    salario = traduzir(F.col("ano"), regras["salario_minimo"], "ano")
    renda, componentes = F.col("renda_domiciliar"), F.col("componentes_domicilio")
    passou = (
        (renda > F.lit(float(limite)) * salario * componentes).cast("int")
        for limite in regras["faixas_salario_minimo"]
    )
    # Fica nula para quem não entra na renda do domicílio (pensionista, por exemplo).
    codigo = (F.lit(1) + reduce(add, passou)).cast("string")
    return traduzir(codigo, rotulos, "faixa_renda")
```

Para salvar qualquer tabela nas três camadas, [`src/tabelas.py`](src/tabelas.py) grava em formato **Delta Lake**:

```python
def gravar(spark, dados, config, camada, tabela):
    """Substitui a tabela inteira. Repetir a gravação dá o mesmo conteúdo."""
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {config['esquemas'][camada]}")
    (
        dados.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .option("compression", "zstd")
        .saveAsTable(nome_tabela(config, camada, tabela))
    )
```

### Por que o peso amostral muda tudo no SQL?

Em uma pesquisa domiciliar do IBGE, cada pessoa entrevistada representa uma quantidade diferente de brasileiros (a coluna `peso`). Veja como calcular a população adulta representada e a prevalência ponderada de sintomas depressivos em `ouro.base_analitica`:

```sql
SELECT
    ano,
    COUNT(*) AS adultos_amostra,
    CAST(ROUND(SUM(peso)) AS BIGINT) AS populacao_representada,
    ROUND(
        100.0 * SUM(CASE WHEN sintomas_depressivos THEN peso ELSE 0 END) / SUM(peso),
        1
    ) AS prevalencia_ponderada_pct
FROM ouro.base_analitica
WHERE na_analise
GROUP BY ano
ORDER BY ano
```

Saída real da consulta:

```text
+----+---------------+----------------------+-------------------------+
|ano |adultos_amostra|populacao_representada|prevalencia_ponderada_pct|
+----+---------------+----------------------+-------------------------+
|2013|60202          |145572210             |7.9                      |
|2019|88531          |159171311             |10.8                     |
+----+---------------+----------------------+-------------------------+
```

Os valores `7.9` e `10.8` batem exatamente com [`resultados/resumo.md`](resultados/resumo.md).

---

## Etapa 6 — Desenho amostral, análise e sigilo

### Por que o SQL sozinho não basta para o intervalo de confiança?

A consulta SQL acima acerta a **estimativa pontual** (`7,9%` e `10,8%`), mas não sabe que o IBGE sorteou primeiro áreas geográficas (**UPAs** dentro de **estratos**) e só depois domicílios e moradores. Moradores da mesma área se parecem mais entre si do que pessoas sorteadas ao acaso no país inteiro. Ignorar isso deixaria os intervalos de confiança artificialmente estreitos.

Em [`src/desenho.py`](src/desenho.py), a classe `Desenho` implementa a **linearização de Taylor** usando NumPy e SciPy. Cada estimador devolve o valor calculado e a **influência** de cada pessoa na conta:

```python
    def media(self, y, dominio):
        """Média de y no subgrupo. Com y de zeros e uns, é a prevalência."""
        y, dominio = np.asarray(y, dtype=float), np.asarray(dominio, dtype=bool)
        total = self.peso[dominio].sum()
        if total == 0:
            raise ErroEstimacao("subgrupo vazio")
        media = (self.peso[dominio] @ y[dominio]) / total
        return Estimativa(np.array([media]), (dominio * (y - media) / total)[:, None])
```

Note que `dominio` é um vetor de verdadeiros e falsos com o tamanho da amostra inteira. Quem está fora do subgrupo recebe influência `0`, mas permanece na estrutura de estratos e UPAs para que a variância entre áreas seja medida corretamente. Da mesma forma, `regressao(..., familia="poisson")` estima o logaritmo da **Razão de Prevalência (RP)** ajustada pelas variáveis sociodemográficas.

### Precaução contra a subtração entre tabelas

Antes de gravar os resultados em `ouro.analise_*` e `resultados/*.csv`, [`src/sigilo.py`](src/sigilo.py) procura células pequenas, ou diferenças entre duas partes publicadas, que isolem menos de 10 pessoas ou um grupo em que todos tenham sintomas:

```python
def _pequena(n, casos):
    """Poucas pessoas, ou um grupo em que todas têm sintomas. Zero não revela ninguém."""
    return (n > 0) & ((n < MINIMO) | (casos == n))
```

Além de omitir variáveis que violariam essa regra em análises de sensibilidade, o módulo arredonda as contagens à dezena e confere os pares de recortes do mesmo ano antes de publicar. É uma **precaução parcial**: contas que combinam três ou mais números ainda podem limitar um grupo a poucas pessoas. Como os microdados do IBGE já são públicos e sem nomes, o projeto aceita esse limite e o descreve em [`docs/analise.md`](docs/analise.md#sigilo).

### Consultando os resultados publicados com `JOIN` em SQL

A tabela `ouro.categorias` guarda a ordem oficial de exibição de cada variável (para que `"60 anos ou mais"` não fique ordenado alfabeticamente). Podemos juntá-la (`JOIN`) com `ouro.analise_associacao`:

```sql
SELECT
    a.ano,
    a.grupo AS faixa_etaria,
    a.estimativa AS rp_ajustada,
    a.ic_inf,
    a.ic_sup,
    a.q_valor
FROM ouro.analise_associacao AS a
JOIN ouro.categorias AS c
  ON c.variavel = a.variavel AND c.valor = a.grupo
WHERE a.amostra = 'principal'
  AND a.agrupamento = 'principal'
  AND a.desfecho = 'sintomas'
  AND a.variavel = 'faixa_etaria'
  AND a.medida = 'rp_ajustada'
ORDER BY a.ano, c.ordem
```

Saída real da consulta:

```text
+----+---------------+-----------+------+------+-------+
|ano |faixa_etaria   |rp_ajustada|ic_inf|ic_sup|q_valor|
+----+---------------+-----------+------+------+-------+
|2013|18 a 24 anos   |1.23       |0.92  |1.65  |0.417  |
|2013|25 a 39 anos   |1.0        |0.85  |1.19  |0.98   |
|2013|40 a 59 anos   |1.02       |0.87  |1.2   |0.912  |
|2013|60 anos ou mais|0.78       |0.64  |0.95  |0.105  |
|2019|18 a 24 anos   |0.83       |0.65  |1.06  |0.386  |
|2019|25 a 39 anos   |0.95       |0.83  |1.08  |0.715  |
|2019|40 a 59 anos   |0.98       |0.88  |1.09  |0.908  |
|2019|60 anos ou mais|0.72       |0.63  |0.83  |1.29E-4|
+----+---------------+-----------+------+------+-------+
```

Ali está a resposta central do projeto: entre 18 e 59 anos todos os intervalos incluem `1.0` (sem evidência estatística de diferença), enquanto em 60 anos ou mais a RP ajustada fica abaixo de `1.0` nos dois anos. Em 2019 ela resiste à correção para múltiplos testes (`q < 0,001`); em 2013, não (`q = 0,105`). Cuidado ao ler limites que aparecem como `1.0`: eles estão arredondados, e quem decide é o valor de p.

---

## Etapa 7 — Gráficos, dashboard sem Spark e testes

Tanto [`src/graficos.py`](src/graficos.py) quanto o dashboard [`app.py`](app.py) precisam ser rápidos e não devem depender do Java nem disputar o catálogo local (Derby, que só aceita um processo por vez). Por isso [`src/tabelas.py`](src/tabelas.py) oferece `ler_sem_spark`, que lê os arquivos Delta diretamente para o pandas usando o pacote `deltalake`:

```python
    from deltalake import DeltaTable

    pasta = pasta_local(config, camada, tabela)
    if not (pasta / "_delta_log").is_dir():
        raise FileNotFoundError(
            f"A tabela {nome_tabela(config, camada, tabela)} não existe. "
            "Rode python -m src.pipeline."
        )
    return DeltaTable(pasta).to_pandas(columns=colunas, engine="datafusion")
```

Na pasta [`tests/`](tests/), a suíte `pytest` verifica cada peça: desde exemplos de seis pessoas calculados à mão para testar a linearização de Taylor até testes que leem a documentação e conferem se todos os números com intervalo de confiança citados nos textos existem nos arquivos gerados pelo código.

---

## 10 perguntas de entrevista sobre o projeto

### 1. Por que usar PySpark, Delta Lake e arquitetura medalhão (Bronze, Prata e Ouro) se os dados da PNS cabem na memória de um computador?

**Resposta:** Dois motivos: reprodutibilidade em camadas e portabilidade para nuvem (como Databricks) sem reescrever o pipeline. Separar Bronze (registro bruto intocado com hash de origem), Prata (entrevistas limpas e tipadas) e Ouro (variáveis analíticas e tabelas agregadas com sigilo) isola responsabilidades: se uma regra analítica mudar, não é preciso reprocessar o arquivo bruto; se uma nova coluna do questionário for necessária, ela já está salva na Bronze. O Delta Lake garante escrita transacional (`overwrite` atômico) e leitura leve fora do Spark com a biblioteca `deltalake`.

### 2. Qual é o maior risco ao ingerir microdados posicionais do IBGE e como o projeto o resolve?

**Resposta:** Em arquivos de largura fixa sem cabeçalho, errar a posição inicial ou a largura em um caractere não gera erro de leitura: o programa simplesmente recorta o pedaço errado da linha e mistura variáveis em silêncio. O projeto centraliza todas as posições em `config/variaveis.yaml` e executa `src/conferir_variaveis.py` antes do pipeline, cruzando o YAML com o dicionário oficial `.xls`, o script `input_*.sas` (incluindo a verificação de que todas as variáveis do SAS cobrem o registro sem buracos nem sobreposições) e os valores reais observados nos microdados.

### 3. Por que `traduzir()` usa `F.raise_error` na camada Prata em vez de converter códigos desconhecidos em `NULL`?

**Resposta:** Porque transformar um valor inesperado em `NULL` esconde erros de mapeamento ou mudanças não documentadas no dado bruto, alterando denominadores e médias sem ninguém notar. No projeto, ausências legítimas previstas no dicionário (`""`, `"."` ou códigos explícitos de `"Ignorado"`/`"Não aplicável"`) são mapeadas de forma declarada para nulo; qualquer outro código fora do mapa interrompe o pipeline imediatamente com mensagem indicando a variável e o valor encontrado.

### 4. Por que a faixa de renda em salários mínimos foi calculada por multiplicação (`renda_domiciliar > limite * salario * componentes`) em vez de usar a renda per capita pronta (`VDF003`)?

**Resposta:** Porque `VDF004` (faixa pronta em salários mínimos) só existe em 2019, e `VDF003` (renda per capita em reais) vem arredondada para o inteiro mais próximo. Em famílias cuja renda cai perto da fronteira de ¼, ½ ou 1 salário mínimo, o arredondamento prévio muda a pessoa de faixa. Ao comparar a renda domiciliar total diretamente contra `limite × salário mínimo × número de componentes`, sem divisão nem arredondamento, a regra reproduz `VDF004` em 100% dos 279.210 moradores com renda em 2019 (partir de `VDF003` erraria 423 adultos entrevistados) e aplica exatamente o mesmo critério a 2013.

### 5. Por que as 2.315 entrevistas de jovens de 15 a 17 anos em 2019 permanecem em `ouro.base_analitica` com `na_analise = false` em vez de serem filtradas fora da tabela?

**Resposta:** Em amostras complexas estratificadas e conglomeradas, subgrupos (como adultos de 18 anos ou mais, idosos ou mulheres) devem ser tratados como **domínios**, nunca apagando linhas da amostra antes do cálculo do erro-padrão. A variância por linearização de Taylor depende da variação dos totais entre todas as UPAs dentro de cada estrato; remover linhas fisicamente pode eliminar UPAs ou até deixar estratos com UPA única num recorte, distorcendo os graus de liberdade e os intervalos de confiança.

### 6. Como o projeto validou os erros-padrão e as regressões sob desenho amostral complexo sem ter o software R instalado na máquina?

**Resposta:** Por cinco frentes independentes: (1) testes unitários com bases pequenas calculadas passo a passo para média, domínio, pós-estratificação e estrato com UPA única; (2) comparação com o pacote `svy` em Python nos microdados reais, obtendo estimativas e erros-padrão idênticos (`razao_ep = 1,00000` nas 32 comparações em `resultados/validacao_desenho.csv`); (3) comparação com `statsmodels` em cenário de estrato único; (4) bootstrap de Rao-Wu com 2.000 réplicas reamostrando UPAs e recalibrando os pesos sem usar Taylor (diferença menor que 5% nos grupos com boa precisão); e (5) comparação com dois artigos publicados sobre a PNS, em que 24 das 25 estimativas pontuais são iguais após arredondar (os intervalos são idênticos em 5). O corte de participação usado nessa comparação foi inferido pelo projeto.

### 7. Por que estimar Razão de Prevalência (RP) com regressão de Poisson em vez de Odds Ratio (razão de chances) com regressão logística?

**Resposta:** Em estudos transversais, quando o desfecho não é raro — os sintomas depressivos aparecem em 10,8% dos adultos em 2019 e chegam a mais de 15% em alguns grupos —, a razão de chances afasta-se da razão de prevalências e costuma ser mal interpretada como risco relativo. A regressão de Poisson ponderada, combinada com variância robusta ao desenho amostral por linearização de Taylor, estima diretamente a Razão de Prevalência (`frequente / infrequente`), que tem leitura intuitiva.

### 8. Por que a conclusão muda entre a RP bruta e a RP ajustada no total de 2019, e por que usar correção de Benjamini-Hochberg nos subgrupos?

**Resposta:** No total de 2019, a RP bruta é 0,99 (0,92 a 1,06) — sem evidência estatística de diferença — enquanto a RP ajustada é 0,89 (0,83 a 0,95). Isso é compatível com confundimento sociodemográfico: mulheres, por exemplo, têm prevalência bem maior de sintomas depressivos e também frequentam mais atividades religiosas semanais (43,0% contra 31,3% dos homens em 2019), o que pode mascarar a diferença na comparação bruta. Já nos subgrupos, como testamos 27 categorias em dois anos (54 testes na família principal), esperaríamos cerca de 2,7 resultados com `p < 0,05` por puro acaso mesmo se não houvesse diferença alguma; o valor *q* de Benjamini-Hochberg controla a taxa de falsas descobertas, reduzindo de 12 subgrupos com `p < 0,05` para 4 com `q < 0,05` na RP ajustada.

### 9. Se os microdados da PNS são públicos e sem nomes, por que criar `src/sigilo.py` e impedir o dashboard de ler `ouro.base_analitica`?

**Resposta:** Por precaução, e não como garantia. Tabelas agregadas podem funcionar como atalho para isolar respostas individuais por **ataque de subtração**: por exemplo, comparar a amostra completa com a análise de sensibilidade que retira a entrevista de maior peso revelaria exatamente as respostas de uma única pessoa por ano. O módulo `src/sigilo.py` exige mínimo de 10 pessoas em cada célula das tabelas da análise e na diferença entre dois recortes, quando um está dentro do outro, arredonda contagens à dezena e suprime a variável inteira quando uma categoria falha. O dashboard lê só `ouro.analise_*` e `ouro.categorias`, então nenhum filtro recalcula microdados nem mostra algo além do que já foi publicado. O limite precisa ser dito com clareza: a conferência olha pares de recortes, e quem combinar três ou mais números ainda pode chegar a grupos pequenos. Quem quiser as entrevistas anonimizadas também pode baixá-las direto do IBGE.

### 10. Se alguém concluir a partir do gráfico que "frequentar atividades religiosas previne depressão em idosos", o que está errado nessa afirmação?

**Resposta:** Há quatro erros nessa leitura. Primeiro, a PNS é **transversal**: mede frequência e sintomas no mesmo momento e não descarta a **causalidade reversa** — quem está deprimido ou fisicamente debilitado pode sair menos de casa (tanto que, restringindo aos idosos que responderam sem informante substituto em 2019, a RP bruta passa de 0,81 (0,71 a 0,93) para 0,89 (0,77 a 1,03), sem evidência de diferença, e acrescentar variáveis de saúde e hábitos aproxima a RP ajustada de 1). Segundo, a pergunta mede **atividades coletivas**, misturando prática religiosa com convivência comunitária e apoio social. Terceiro, o PHQ-9 (≥ 10) é **rastreio** de sintomas recentes, não diagnóstico clínico, e a PNS não informa qual é a religião da pessoa. Quarto, em adultos de 18 a 59 anos não há evidência de diferença após o ajuste, e na análise bruta há grupos com resultado contrário (mais sintomas entre frequentes, como Norte em 2013 e renda até ¼ salário mínimo em 2019).
