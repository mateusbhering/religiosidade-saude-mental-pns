"""Escreve resultados/resumo.md a partir das tabelas da análise.

Os textos do projeto citam os números daqui. Nada é calculado neste módulo além da
formatação, e nenhuma frase escolhe resultados: todos os subgrupos aparecem.
"""

TOTAL = "total"
VARIAVEIS = {
    TOTAL: "Total", "faixa_etaria": "Idade", "sexo": "Sexo", "faixa_renda": "Renda per capita",
    "escolaridade_grupo": "Escolaridade", "cor_raca": "Cor ou raça", "regiao": "Região",
}
AGRUPAMENTOS = {
    "principal": "Principal: pelo menos uma vez por semana",
    "alternativo": "Alternativo: pelo menos 2 a 3 vezes por mês",
    "alguma_vez": "Complementar: pelo menos uma vez no ano",
}


def montar(tabelas, plano):
    prevalencia = tabelas["analise_prevalencia"]
    associacao = tabelas["analise_associacao"]
    testes = tabelas["analise_testes"]
    anos = sorted(int(ano) for ano in associacao["ano"].unique())
    partes = [
        _abertura(),
        "## Resultado principal no total\n",
        _tabela_total(prevalencia, associacao, anos),
        _leitura_do_total(associacao, anos),
        "## Resultado principal por grupo\n",
        "Prevalência em cada parte, diferença em pontos percentuais (p.p.) e razão de "
        "prevalência (RP), sempre frequente contra infrequente. O q corrige a RP ajustada pelas "
        "comparações múltiplas.\n",
        *(f"### {ano}\n\n{_tabela_grupos(prevalencia, associacao, ano)}" for ano in anos),
        "## Em quais grupos aparece e em quais não\n",
        "A classificação usa o valor de p, calculado antes de arredondar: p < 0,05 equivale a um "
        "intervalo que não inclui 1, mesmo quando o limite aparece escrito como 1,00. Um grupo "
        "com evidência de diferença e outro sem não prova que os dois são diferentes entre si; "
        "para isso existe o teste da seção seguinte.\n",
        *(_listas(associacao, ano, medida)
          for medida in ("rp_bruta", "rp_ajustada") for ano in anos),
        "## A associação muda com a idade?\n",
        _interacoes(testes),
        "## Outros agrupamentos da participação\n",
        _agrupamentos(associacao, anos),
        "## As seis respostas originais\n",
        _seis_categorias(prevalencia, associacao, testes, anos),
        "## PHQ-9 como pontuação (0 a 27)\n",
        _phq9(prevalencia, associacao, anos),
        "## Sensibilidade\n",
        _sensibilidade(associacao, testes, tabelas["analise_sensibilidade"], plano, anos),
        "## Comparação com os resultados publicados\n",
        _literatura(tabelas["analise_literatura"]),
        "## Quantas comparações foram feitas\n",
        _comparacoes(tabelas["analise_comparacoes"], testes),
        "## Estimativas sem intervalo de confiança\n",
        _sem_intervalo(prevalencia),
    ]
    return "\n".join(partes).rstrip() + "\n"


# Formatação ----------------------------------------------------------------------


def numero(valor, casas=2):
    """1234.5 vira 1.234,5. Sem valor vira travessão."""
    if valor != valor or valor is None:
        return "–"
    texto = f"{valor:,.{casas}f}"
    if float(texto.replace(",", "")) == 0:
        texto = texto.lstrip("-")
    return texto.translate(str.maketrans(",.", ".,"))


def com_ic(valor, inferior, superior, casas=2):
    if valor != valor:
        return "–"
    if inferior != inferior:
        return numero(valor, casas)
    return f"{numero(valor, casas)} ({numero(inferior, casas)} a {numero(superior, casas)})"


def probabilidade(p):
    if p != p:
        return "–"
    return "< 0,001" if p < 0.001 else numero(p, 3)


def p_com_sinal(p, nome="p"):
    """"p = 0,049" ou "p < 0,001", sem juntar os dois sinais."""
    texto = probabilidade(p)
    return f"{nome} {texto}" if texto.startswith("<") else f"{nome} = {texto}"


def _tabela(cabecalho, linhas):
    linhas = [cabecalho, ["---"] * len(cabecalho), *linhas]
    return "\n".join("| " + " | ".join(map(str, linha)) + " |" for linha in linhas) + "\n"


def _escolher(tabela, **filtros):
    for coluna, valor in filtros.items():
        tabela = tabela[tabela[coluna] == valor]
    return tabela


def _uma(tabela, **filtros):
    achadas = _escolher(tabela, **filtros)
    if len(achadas) != 1:
        raise LookupError(f"esperava uma linha, achei {len(achadas)}: {filtros}")
    return achadas.iloc[0]


def _medida(associacao, casas=2, **filtros):
    x = _uma(associacao, **filtros)
    return com_ic(x["estimativa"], x["ic_inf"], x["ic_sup"], casas)


def _prevalencia(prevalencia, **filtros):
    x = _uma(prevalencia, **filtros)
    return com_ic(x["prevalencia_pct"], x["ic_inf"], x["ic_sup"], 1)


# Partes ----------------------------------------------------------------------------


def _abertura():
    return """# Resumo dos resultados

Gerado por `python -m src.analise`. Não edite: os textos do projeto citam estes números.

- **O que é medido:** sintomas depressivos nas duas últimas semanas (PHQ-9 de 10 ou mais). Não é diagnóstico.
- **Quem:** moradores de 18 anos ou mais, com o peso e o desenho amostral da PNS. Entre parênteses, o intervalo de confiança de 95%.
- **Frequente:** foi a atividades religiosas coletivas pelo menos uma vez por semana nos últimos 12 meses. **Infrequente:** todas as outras respostas, inclusive nenhuma vez.
- **Razão de prevalência (RP):** frequente dividido por infrequente. Abaixo de 1, menos sintomas entre os frequentes; acima de 1, mais. A ajustada leva em conta idade, sexo, renda, escolaridade, cor ou raça e região.
- **Limites:** é um retrato de um momento. Mostra associação, não causa: quem está com sintomas pode deixar de frequentar. A PNS não informa a religião da pessoa.
- **Sigilo:** as contagens estão arredondadas à dezena, e partes que isolariam menos de 10 pessoas não aparecem. É uma precaução parcial, não uma garantia: o que ela cobre e o que não cobre está em `docs/analise.md`. Os n exatos por ano estão em `contagens.csv`.
"""


def _tabela_total(prevalencia, associacao, anos):
    linhas = []
    for ano in anos:
        base = {"ano": ano, "amostra": "principal", "variavel": TOTAL}
        do_ano = base | {"agrupamento": "principal"}
        todos = _uma(prevalencia, **base, agrupamento="nenhum")
        linhas.append([
            ano, numero(todos["n"], 0),
            numero(_uma(associacao, **do_ano, medida="rp_ajustada")["n_modelo"], 0),
            com_ic(todos["prevalencia_pct"], todos["ic_inf"], todos["ic_sup"], 1),
            _prevalencia(prevalencia, **do_ano, participacao="frequente"),
            _prevalencia(prevalencia, **do_ano, participacao="infrequente"),
            *(_medida(associacao, casas, **do_ano, medida=medida) for medida, casas in
              (("diferenca_pp", 1), ("rp_bruta", 2), ("rp_ajustada", 2))),
        ])
    return _tabela(["Ano", "n", "n no modelo ajustado", "Todos (%)", "Frequentes (%)", "Infrequentes (%)",
                    "Diferença (p.p.)", "RP bruta", "RP ajustada"], linhas)


def _leitura_do_total(associacao, anos):
    def p(ano, medida, amostra="principal"):
        return probabilidade(_uma(associacao, ano=ano, amostra=amostra, agrupamento="principal",
                                  variavel=TOTAL, medida=medida)["p_valor"])

    valores = "; ".join(
        f"{ano}: diferença em p.p., {p(ano, 'diferenca_pp')}; RP bruta, {p(ano, 'rp_bruta')} "
        f"({p(ano, 'rp_bruta', 'sem_pos_estratificacao')} sem a pós-estratificação); "
        f"RP ajustada, {p(ano, 'rp_ajustada')}" for ano in anos)
    return (f"Valores de p. {valores}.\n\n"
            "As prevalências e a RP bruta comparam os grupos como eles são. A RP ajustada compara "
            "pessoas parecidas nas outras variáveis e pode levar a outra conclusão. Um p perto de "
            "0,05 muda de lado com variações pequenas no método: não deve ser lido como sim ou "
            "não.\n")


def _tabela_grupos(prevalencia, associacao, ano):
    base = {"ano": ano, "amostra": "principal", "agrupamento": "principal"}
    linhas = []
    for _, x in _escolher(associacao, **base, medida="rp_ajustada").iterrows():
        if x["variavel"] == TOTAL:
            continue
        do_grupo = base | {"variavel": x["variavel"], "grupo": x["grupo"]}
        linhas.append([
            VARIAVEIS[x["variavel"]], x["grupo"], numero(x["n"], 0), numero(x["n_modelo"], 0),
            _prevalencia(prevalencia, **do_grupo, participacao="frequente"),
            _prevalencia(prevalencia, **do_grupo, participacao="infrequente"),
            _medida(associacao, 1, **do_grupo, medida="diferenca_pp"),
            _medida(associacao, **do_grupo, medida="rp_bruta"),
            com_ic(x["estimativa"], x["ic_inf"], x["ic_sup"]),
            probabilidade(x["q_valor"]), x["precisao"],
        ])
    return _tabela(["Variável", "Grupo", "n", "n no modelo", "Frequentes (%)", "Infrequentes (%)",
                    "Diferença (p.p.)", "RP bruta", "RP ajustada", "q", "Precisão"], linhas)


def _listas(associacao, ano, medida):
    dados = _escolher(associacao, ano=ano, amostra="principal", agrupamento="principal",
                      medida=medida)
    dados = dados[dados["variavel"] != TOTAL]
    estimavel = dados["p_valor"].notna()
    diferente = dados["p_valor"] < 0.05
    abaixo, acima = diferente & (dados["estimativa"] < 1), diferente & (dados["estimativa"] > 1)
    resistem = dados["q_valor"] < 0.05

    def listar(quais):
        itens = [
            f"{VARIAVEIS[x['variavel']].lower()}, {x['grupo'][0].lower() + x['grupo'][1:] if x['variavel'] != 'regiao' else x['grupo']}: "
            f"{com_ic(x['estimativa'], x['ic_inf'], x['ic_sup'])}"
            + (" [imprecisa]" if x["precisao"] == "imprecisa" else "")
            for _, x in dados[quais].iterrows()
        ]
        return "; ".join(itens) if itens else "nenhum"

    nome = {"rp_bruta": "RP bruta", "rp_ajustada": "RP ajustada"}[medida]
    return f"""**{nome}, {ano}**, {len(dados)} subgrupos:

- Menos sintomas entre os frequentes, e resiste à correção (q < 0,05): {listar(abaixo & resistem)}.
- Menos sintomas entre os frequentes, mas não resiste à correção: {listar(abaixo & ~resistem)}.
- Mais sintomas entre os frequentes, e resiste à correção: {listar(acima & resistem)}.
- Mais sintomas entre os frequentes, mas não resiste à correção: {listar(acima & ~resistem)}.
- Sem evidência estatística de diferença (o intervalo inclui 1): {int((estimavel & ~diferente).sum())} subgrupos.
- Não estimável (uma das partes sem casos, ou desenho insuficiente): {int((~estimavel).sum())} subgrupos.
"""


ESCALAS = (
    ("sintomas", "bruto", "razao", "RP bruta"),
    ("sintomas", "ajustado", "razao", "RP ajustada"),
    ("sintomas", "bruto", "diferenca", "Diferença em p.p."),
    ("phq9", "ajustado", "diferenca", "PHQ-9 médio, ajustado"),
)


def _interacoes(testes):
    dados = _escolher(testes, amostra="principal", tipo="interacao")
    linhas = []
    for (agrupamento, variavel, ano), grupo in dados.groupby(
            ["agrupamento", "variavel", "ano"], sort=False):
        if agrupamento != "principal" and variavel != "faixa_etaria":
            continue
        celulas = []
        for desfecho, modelo, escala, _ in ESCALAS:
            x = _uma(grupo, desfecho=desfecho, modelo=modelo, escala=escala)
            q = f" (q {probabilidade(x['q_valor'])})" if x["q_valor"] == x["q_valor"] else ""
            celulas.append(probabilidade(x["p_valor"]) + q)
        linhas.append([VARIAVEIS[variavel], AGRUPAMENTOS[agrupamento].split(":")[0], ano,
                       *celulas])
    return (
        "Teste de Wald conjunto. Um p pequeno indica que a associação não é a mesma em todos os "
        "grupos; não diz em qual deles nem em que sentido. A idade era a pergunta do projeto; as "
        "outras variáveis são exploratórias e trazem também o q.\n\n"
        + _tabela(["Variável", "Agrupamento", "Ano", *(f"p, {e[-1]}" for e in ESCALAS)], linhas)
        + "\nO teste ajustado usa um modelo só para todas as idades: sexo, renda, escolaridade, "
        "cor ou raça e região têm o mesmo efeito em todas as faixas. As RP ajustadas de cada faixa, "
        "nas tabelas acima, vêm de um modelo por faixa. Comparadas diretamente essas quatro RP "
        "(conta acrescentada depois da revisão), o p da idade é: "
        + "; ".join(f"{x['ano']}, {probabilidade(x['p_valor'])}" for _, x in _escolher(
            dados, modelo="ajustado_separado").iterrows()) + ".\n")


def _agrupamentos(associacao, anos):
    linhas = []
    for agrupamento, nome in AGRUPAMENTOS.items():
        for ano in anos:
            dados = _escolher(associacao, ano=ano, amostra="principal", agrupamento=agrupamento)
            for medida, rotulo in (("rp_bruta", "bruta"), ("rp_ajustada", "ajustada")):
                desta = _escolher(dados, medida=medida)
                desta = desta[desta["variavel"].isin([TOTAL, "faixa_etaria"])]
                linhas.append([nome, ano, rotulo, *(
                    com_ic(x["estimativa"], x["ic_inf"], x["ic_sup"])
                    for _, x in desta.iterrows())])
    grupos = [x if x != "Todos" else "Total" for x in desta["grupo"]]
    return ("RP de quem participa mais contra quem participa menos, em cada corte.\n\n"
            + _tabela(["Agrupamento", "Ano", "RP", *grupos], linhas))


def _seis_categorias(prevalencia, associacao, testes, anos):
    linhas = []
    for ano in anos:
        base = {"ano": ano, "amostra": "principal", "agrupamento": "seis_categorias",
                "variavel": TOTAL}
        for _, x in _escolher(prevalencia, **base).iterrows():
            razoes = ["1 (referência)"] * 2
            if x["participacao"] != "Nenhuma vez":
                razoes = [_medida(associacao, **base, categoria=x["participacao"], medida=medida)
                          for medida in ("rp_bruta", "rp_ajustada")]
            linhas.append([ano, x["participacao"], numero(x["n"], 0),
                           numero(x["participacao_pct"], 1),
                           com_ic(x["prevalencia_pct"], x["ic_inf"], x["ic_sup"], 1),
                           com_ic(x["phq9_media"], x["phq9_ic_inf"], x["phq9_ic_sup"]), *razoes])
    conjunto = _escolher(testes, tipo="categorias", desfecho="sintomas")
    frases = "; ".join(
        f"{x['ano']}, {x['modelo']}: {probabilidade(x['p_valor'])}"
        for _, x in conjunto.iterrows())
    return (_tabela(["Ano", "Frequência", "n", "% das pessoas", "Prevalência (%)", "PHQ-9 médio",
                     "RP bruta", "RP ajustada"], linhas)
            + f"\nTeste conjunto de que as seis respostas têm a mesma prevalência, valor de p: {frases}.\n")


def _phq9(prevalencia, associacao, anos):
    linhas = []
    for ano in anos:
        base = {"ano": ano, "amostra": "principal", "agrupamento": "principal"}
        for _, x in _escolher(associacao, **base, medida="diferenca_media_ajustada").iterrows():
            do_grupo = base | {"variavel": x["variavel"], "grupo": x["grupo"]}
            medias = [
                numero(_uma(prevalencia, **do_grupo, participacao=parte)["phq9_media"])
                for parte in ("frequente", "infrequente")
            ]
            linhas.append([
                ano, VARIAVEIS[x["variavel"]], x["grupo"], *medias,
                _medida(associacao, **do_grupo, medida="diferenca_media_bruta"),
                com_ic(x["estimativa"], x["ic_inf"], x["ic_sup"]), probabilidade(x["q_valor"])])
    return ("Diferença de médias, frequentes menos infrequentes, em pontos. Negativa: menos "
            "sintomas entre os frequentes.\n\n"
            + _tabela(["Ano", "Variável", "Grupo", "Média, frequentes", "Média, infrequentes",
                       "Diferença bruta", "Diferença ajustada", "q (ajustada)"], linhas))


def _sensibilidade(associacao, testes, sintese, plano, anos):
    nomes = {"principal": "Resultado principal"} | plano["sensibilidades"]
    principal = _escolher(associacao, amostra="principal", agrupamento="principal",
                          medida="rp_ajustada")
    grupos = list(principal[principal["variavel"].isin([TOTAL, "faixa_etaria"])]["grupo"].unique())
    linhas, interacao = [], []
    for ano in anos:
        for amostra, nome in nomes.items():
            base = {"ano": ano, "amostra": amostra, "agrupamento": "principal"}
            for medida, rotulo in (("rp_bruta", "bruta"), ("rp_ajustada", "ajustada")):
                dados = _escolher(associacao, **base, medida=medida)
                dados = dados[dados["variavel"].isin([TOTAL, "faixa_etaria"])].set_index("grupo")
                if len(dados):
                    linhas.append([ano, nome, rotulo, *(
                        com_ic(*dados.loc[g, ["estimativa", "ic_inf", "ic_sup"]])
                        if g in dados.index else "omitida" for g in grupos)])
            teste = _escolher(testes, **base, variavel="faixa_etaria", desfecho="sintomas",
                              escala="razao", modelo="ajustado")
            if len(teste):
                interacao.append(f"{ano}, {nome.lower()}: "
                                 f"{probabilidade(teste['p_valor'].iloc[0])}")
    da_sintese = [
        [nomes[x["amostra"]], x["conjunto"],
         {"rp_bruta": "bruta", "rp_ajustada": "ajustada"}[x["medida"]], x["comparadas"],
         numero(x["maior_mudanca"]), x["cruzam_005"]] for _, x in sintese.iterrows()]
    return (_tabela(["Ano", "Mudança", "RP", *(g if g != "Todos" else "Total" for g in grupos)],
                    linhas)
            + "\nOmitida: a diferença para o resultado principal isolaria menos de 10 pessoas. Pelo "
            "mesmo motivo, a repetição sem a entrevista de maior peso só aparece na síntese.\n"
            + "\nValor de p da interação com a idade (RP ajustada): "
            + "; ".join(interacao) + ".\n"
            + "\n**Síntese**, com os dois anos juntos. A maior mudança é a distância entre a RP da "
            "repetição e a do resultado principal. A última coluna conta as RP em que o p passa de um "
            "lado para o outro de 0,05.\n\n"
            + _tabela(["Mudança", "Grupos", "RP", "RP comparadas", "Maior mudança",
                       "Cruzam 0,05"], da_sintese))


def _literatura(literatura):
    if literatura.empty:
        return "Sem dados dos grupos comparados.\n"
    linhas = []
    outro = literatura[~literatura["filtro_do_artigo"].astype(bool)]
    literatura = literatura[literatura["filtro_do_artigo"].astype(bool)]
    for _, x in literatura.iterrows():
        razao = x["medida"] != "prevalencia_pct"
        casas = 2 if razao else 1
        linhas.append([
            f"{x['estudo'].capitalize()}, {x['ano']}",
            {"prevalencia_pct": "Prevalência (%)", "rp_bruta": "RP bruta",
             "rp_ajustada": "RP ajustada"}[x["medida"]],
            x["sexo"], x["participacao"], numero(x["n_projeto"], 0),
            com_ic(x["publicado"], x["publicado_ic_inf"], x["publicado_ic_sup"], casas),
            com_ic(x["projeto"], x["projeto_ic_inf"], x["projeto_ic_sup"], casas),
            "–" if razao else (f"{numero(x['projeto_ic_simetrico_inf'], 1)} a "
                               f"{numero(x['projeto_ic_simetrico_sup'], 1)}"),
            "sim" if x["valor_igual"] else "**não**",
        ])
    iguais = int(literatura["valor_igual"].sum())
    return (
        "O corte, pelo menos 2 a 3 vezes por mês, foi inferido pelo projeto: os artigos não "
        "informam quais respostas entram em cada grupo, e este reproduz a distribuição que eles "
        "publicaram. \"Infrequente\" é quem fica abaixo do corte. A RP desta tabela é infrequente "
        "dividido por frequente, como no artigo dos idosos. O n é o do grupo, antes do ajuste: a RP "
        "ajustada usa algumas pessoas a menos.\n\n"
        + _tabela(["Estudo", "Medida", "Sexo", "Participação", "n do grupo", "Publicado",
                   "Projeto", "IC simétrico do projeto", "Valor igual?"], linhas)
        + f"\nEstimativas pontuais iguais, depois de arredondar: {iguais} de {len(literatura)}. O "
        f"intervalo de confiança também é idêntico em {int(literatura['ic_igual'].sum())}. "
        "O motivo da diferença está em `docs/analise.md`.\n"
        + _outro_filtro(literatura, outro))


def _outro_filtro(literatura, outro):
    """Os jovens dos dois anos, com e sem as respostas dadas por outra pessoa."""
    linhas = []
    for _, x in outro.iterrows():
        do_artigo = _uma(literatura, estudo=x["estudo"], ano=x["ano"], sexo=x["sexo"],
                         medida=x["medida"], participacao=x["participacao"])
        lados = sorted((do_artigo, x), key=lambda lado: lado["quem_respondeu"] != "todos")
        linhas.append([x["ano"], x["participacao"], *(
            f"{com_ic(lado['projeto'], lado['projeto_ic_inf'], lado['projeto_ic_sup'], 1)}, "
            f"n = {numero(lado['n_projeto'], 0)}"
            + (" (o do artigo)" if lado["filtro_do_artigo"] else "") for lado in lados)])
    if not linhas:
        return ""
    return ("\n**Jovens: o filtro muda de um ano para o outro.** Para chegar aos n publicados é "
            "preciso incluir todas as respostas em 2013 e, em 2019, só as da própria pessoa. A "
            "tabela mostra as prevalências (%) com os dois filtros. Não sabemos se a diferença foi "
            "intencional: é uma incerteza do método ao comparar os anos.\n\n"
            + _tabela(["Ano", "Participação", "Todas as respostas", "Só da própria pessoa"],
                      linhas))


def _comparacoes(comparacoes, testes):
    principais = _escolher(comparacoes, amostra="principal", nivel="subgrupos")
    linhas = [
        [AGRUPAMENTOS.get(x["agrupamento"], "Seis respostas contra nenhuma vez"),
         {"rp_ajustada": "RP ajustada", "diferenca_media_ajustada": "PHQ-9 médio, ajustado",
          "rp_bruta": "RP bruta", "diferenca_media_bruta": "PHQ-9 médio, bruto",
          "diferenca_pp": "Diferença em p.p."}[x["medida"]],
         x["testes"], x["nao_estimaveis"], numero(x["esperados_ao_acaso"], 1),
         x["p_menor_005_a_menos"], x["p_menor_005_a_mais"],
         x["q_menor_005_a_menos"], x["q_menor_005_a_mais"]]
        for _, x in principais.iterrows()
    ]
    associacoes = int(comparacoes["testes"].sum())
    da_principal = int(_escolher(comparacoes, amostra="principal")["testes"].sum())
    conjuntos = int(testes["p_valor"].notna().sum())
    return (
        f"Ao todo, são {numero(associacoes + conjuntos, 0)} valores de p: "
        f"{numero(da_principal, 0)} de associações na análise principal, "
        f"{numero(associacoes - da_principal, 0)} nas repetições de sensibilidade e {conjuntos} "
        "testes conjuntos. Ficam fora dessa conta os da repetição sem a entrevista de maior peso, "
        "que só tem síntese. Muitos repetem a mesma comparação de outro jeito, então não são "
        "independentes. A tabela conta os subgrupos, nos dois anos juntos: \"a menos\" é menos "
        "sintomas entre quem participa mais.\n\n"
        "A coluna dos esperados por acaso é 5% dos testes. É a média que se teria se **nenhum** "
        "subgrupo tivesse diferença de verdade (todas as hipóteses nulas verdadeiras). Não é uma "
        "estimativa de quantos dos resultados encontrados são falsos.\n\n"
        + _tabela(["Agrupamento", "Medida", "Testes", "Não estimáveis",
                   "p < 0,05 esperados se não houvesse diferença alguma",
                   "p < 0,05, a menos", "p < 0,05, a mais", "q < 0,05, a menos",
                   "q < 0,05, a mais"], linhas))


def _sem_intervalo(prevalencia):
    # No total sem divisão, a participação é 100% por definição; aqui só importa a prevalência.
    sem = prevalencia[prevalencia["motivo_sem_ic"].notna()]
    if sem.empty:
        return "Nenhuma prevalência publicada está sem intervalo.\n"
    linhas = [
        [x["ano"], AGRUPAMENTOS.get(x["agrupamento"], "Seis respostas").split(":")[0],
         x["participacao"], VARIAVEIS[x["variavel"]], x["grupo"], numero(x["n"], 0),
         numero(x["prevalencia_pct"], 1), x["motivo_sem_ic"]] for _, x in sem.iterrows()]
    return ("Com uma UPA só em cada estrato do grupo, não sobram graus de liberdade para medir a "
            "incerteza. A estimativa fica na tabela, marcada como imprecisa, e não deve ser usada.\n\n"
            + _tabela(["Ano", "Agrupamento", "Participação", "Variável", "Grupo", "n",
                       "Prevalência (%)", "Motivo"], linhas))
