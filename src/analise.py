"""Etapa 5: associação entre participação religiosa e sintomas depressivos.

Uso: python -m src.analise. O pipeline também a executa, no fim.

Lê ouro.base_analitica e grava na ouro as tabelas analise_*, os mesmos números em
resultados/*.csv e um resumo em resultados/resumo.md. Só saem agregados, e só depois de
passar por src/sigilo.py.

O plano (grupos, ajuste, sensibilidades, precisão) está em config/analise.yaml. O
cálculo com peso, estrato e UPA está em src/desenho.py. O método em linguagem simples
está em docs/analise.md. Os dados são transversais: associação, nunca causa.
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import pandas as pd
import yaml

from src import conferir_variaveis, ouro, resumo, sigilo
from src.config import carregar_config
from src.desenho import (
    Desenho, ErroEstimacao, Estimativa, benjamini_hochberg, intervalo, intervalo_proporcao,
    teste_wald, valor_p,
)
from src.sessao_spark import obter_spark
from src.tabelas import ErroPipeline, gravar, ler, nome_tabela

TOTAL = "total"
TODOS = "Todos"
PRINCIPAL = "principal"

# Nome e tipo de cada coluna das tabelas gravadas, na ordem.
_CHAVE = "ano int, amostra string, agrupamento string"
ESQUEMAS = {
    "analise_prevalencia": _CHAVE + """, participacao string, variavel string, grupo string,
        n long, casos long, populacao long, participacao_pct double,
        participacao_ic_inf double, participacao_ic_sup double,
        prevalencia_pct double, erro_padrao_pp double, ic_inf double, ic_sup double,
        cv double, precisao string, motivo_sem_ic string,
        phq9_media double, phq9_erro_padrao double, phq9_ic_inf double, phq9_ic_sup double,
        phq9_precisao string""",
    "analise_associacao": _CHAVE + """, desfecho string, variavel string, grupo string,
        categoria string, referencia string, medida string,
        estimativa double, erro_padrao double, ic_inf double, ic_sup double,
        p_valor double, q_valor double, n long, n_modelo long, gl int, n_categoria long, n_referencia long,
        casos_categoria long, casos_referencia long, precisao string""",
    "analise_testes": _CHAVE + """, desfecho string, tipo string, variavel string,
        modelo string, escala string, f double, gl_numerador int, gl_denominador int,
        p_valor double, q_valor double, grupos_fora string""",
    "analise_comparacoes": """amostra string, agrupamento string, desfecho string,
        medida string, nivel string, testes long, esperados_ao_acaso double,
        p_menor_005_a_menos long, p_menor_005_a_mais long,
        q_menor_005_a_menos long, q_menor_005_a_mais long, imprecisas long,
        nao_estimaveis long""",
    "analise_sensibilidade": """amostra string, conjunto string, medida string,
        comparadas long, maior_mudanca double, cruzam_005 long""",
    "analise_literatura": """estudo string, fonte string, ano int, medida string,
        sexo string, participacao string, quem_respondeu string, filtro_do_artigo boolean,
        n_publicado long, n_projeto long,
        publicado double, publicado_ic_inf double, publicado_ic_sup double,
        projeto double, projeto_ic_inf double, projeto_ic_sup double,
        projeto_ic_simetrico_inf double, projeto_ic_simetrico_sup double,
        valor_igual boolean, ic_igual boolean""",
}
RAZOES = {"rp_bruta", "rp_ajustada"}


def carregar_plano(config):
    return yaml.safe_load(config["caminhos"]["analise"].read_text(encoding="utf-8"))


class Ano:
    """Um ano da pesquisa: as entrevistas, o desenho e as contas do plano."""

    def __init__(self, base, plano, categorias, pos_estratificar=True):
        # A ordem das linhas não muda o resultado, só o último dígito.
        self.base = base.sort_values("id_pessoa").reset_index(drop=True)
        self.plano = plano
        self.categorias = categorias
        self.numero = int(self.base["ano"].iloc[0])
        self.confianca = plano["nivel_confianca"]
        self.desenho = Desenho(
            self.base["estrato"], self.base["upa"], self.base["peso"],
            self.base["pos_estrato"] if pos_estratificar else None,
        )
        self.y = {
            nome: self.base[regra["coluna"]].to_numpy(dtype=float)
            for nome, regra in plano["desfechos"].items()
        }
        self.analise = self.base["na_analise"].to_numpy(dtype=bool)
        self._iguais = {}

    def igual(self, coluna, valor):
        """Quem tem este valor. Guardado: comparar textos era quase todo o tempo da conta."""
        if (coluna, valor) not in self._iguais:
            quem = (self.base[coluna] == valor).to_numpy()
            quem.flags.writeable = False
            self._iguais[coluna, valor] = quem
        return self._iguais[coluna, valor]

    def subgrupos(self, dominio, variaveis=None):
        """O total e cada categoria de cada variável, como (variável, grupo, domínio)."""
        yield TOTAL, TODOS, dominio
        for variavel in self.plano["grupos"] if variaveis is None else variaveis:
            for grupo in self.categorias[variavel]:
                no_grupo = dominio & self.igual(variavel, grupo)
                if no_grupo.any():
                    yield variavel, grupo, no_grupo

    # Prevalência ---------------------------------------------------------------

    def precisao(self, valor, ep, contagem):
        """`contagem`: casos na amostra, para prevalência; pessoas, para média."""
        regra = self.plano["precisao"]
        cv = ep / valor if valor > 0 else np.inf
        if contagem < regra["minimo_casos"] or cv > regra["cv_imprecisa"]:
            return "imprecisa"
        return "cautela" if cv > regra["cv_cautela"] else "boa"

    def descrever(self, dominio, no_grupo):
        """Prevalência e PHQ-9 médio em `dominio`, que é parte de `no_grupo`."""
        n = int(dominio.sum())
        casos = int(self.y["sintomas"][dominio].sum())
        linha = {
            "n": n, "casos": casos, "populacao": round(self.desenho.peso[dominio].sum()),
        }
        if n == 0:
            return linha | {"precisao": "imprecisa", "phq9_precisao": "imprecisa",
                            "motivo_sem_ic": "ninguém na amostra"}
        parte = self.desenho.media(dominio, no_grupo)
        ep_parte = self.desenho.erro_padrao(parte)[0]
        limites = intervalo_proporcao(
            parte.valor[0], ep_parte, self.desenho.graus_de_liberdade(no_grupo), self.confianca)
        linha |= _nomear("participacao_pct participacao_ic_inf participacao_ic_sup",
                         100 * parte.valor[0], *(100 * limite for limite in limites))

        gl = self.desenho.graus_de_liberdade(dominio)
        prevalencia = self.desenho.media(self.y["sintomas"], dominio)
        p, ep = prevalencia.valor[0], self.desenho.erro_padrao(prevalencia)[0]
        limites = intervalo_proporcao(p, ep, gl, self.confianca)
        linha |= _nomear("prevalencia_pct erro_padrao_pp ic_inf ic_sup",
                         100 * p, 100 * ep, *(100 * limite for limite in limites))
        linha |= {"cv": ep / p if p > 0 else np.nan, "precisao": self.precisao(p, ep, casos),
                  "motivo_sem_ic": _motivo_sem_ic(p, gl)}

        phq9 = self.desenho.media(self.y["phq9"], dominio)
        media, ep = phq9.valor[0], self.desenho.erro_padrao(phq9)[0]
        linha |= _nomear("phq9_media phq9_erro_padrao phq9_ic_inf phq9_ic_sup",
                         media, ep, *intervalo(media, ep, gl, self.confianca))
        return linha | {"phq9_precisao": self.precisao(media, ep, n)}

    def prevalencias(self, exposicao, dominio):
        coluna = self.plano["exposicoes"][exposicao]["coluna"]
        for variavel, grupo, no_grupo in self.subgrupos(dominio):
            for categoria in self.categorias[coluna]:
                yield {
                    "participacao": categoria, "variavel": variavel, "grupo": grupo,
                } | self.descrever(no_grupo & self.igual(coluna, categoria), no_grupo)

    # Associação ----------------------------------------------------------------

    def associacoes(self, exposicao, dominio, ajuste_fino=False):
        """Cada categoria de participação contra a referência, em cada subgrupo."""
        regra = self.plano["exposicoes"][exposicao]
        variaveis = regra.get("associacao_so_em")
        if variaveis:
            variaveis = [nome for nome in variaveis if nome != TOTAL]
        for variavel, grupo, no_grupo in self.subgrupos(dominio, variaveis):
            for desfecho in self.plano["desfechos"]:
                yield from (
                    {"desfecho": desfecho, "variavel": variavel, "grupo": grupo} | linha
                    for linha in self.comparar(
                        regra["coluna"], regra["referencia"], desfecho, no_grupo,
                        fora_do_ajuste=variavel, ajuste_fino=ajuste_fino)
                )

    def comparar(self, coluna, referencia, desfecho, no_grupo, fora_do_ajuste=None,
                 ajuste_fino=False):
        y, prevalencia = self.y[desfecho], desfecho == "sintomas"
        partes = {c: no_grupo & self.igual(coluna, c) for c in self.categorias[coluna]}
        medias, resumos = {}, {}
        for categoria, parte in partes.items():
            n, casos = int(parte.sum()), int(self.y["sintomas"][parte].sum())
            nivel = "imprecisa"
            if n:
                medias[categoria] = media = self.desenho.media(y, parte)
                nivel = self.precisao(media.valor[0], self.desenho.erro_padrao(media)[0],
                                      casos if prevalencia else n)
            resumos[categoria] = (n, casos, nivel)

        alvos = [c for c in partes if c != referencia]
        ajustado, no_modelo = self._ajustado(coluna, referencia, alvos, y, no_grupo,
                                             prevalencia, fora_do_ajuste, ajuste_fino)
        # Cada medida conta só quem entrou nela: o modelo exclui quem não tem cor ou renda.
        n, n_modelo = int(no_grupo.sum()), int(no_modelo.sum())
        gl, gl_modelo = map(self.desenho.graus_de_liberdade, (no_grupo, no_modelo))
        for categoria in alvos:
            medidas = {}
            if categoria in medias and referencia in medias:
                a, b = medias[categoria], medias[referencia]
                diferenca = Estimativa(a.valor - b.valor, a.influencia - b.influencia)
                medidas["diferenca_pp" if prevalencia else "diferenca_media_bruta"] = diferenca
                if prevalencia and a.valor[0] > 0 and b.valor[0] > 0:
                    medidas["rp_bruta"] = Estimativa(
                        np.log(a.valor / b.valor),
                        a.influencia / a.valor - b.influencia / b.valor)
            if categoria in ajustado:
                medidas["rp_ajustada" if prevalencia else "diferenca_media_ajustada"] = (
                    ajustado[categoria])
            (n_a, casos_a, nivel_a), (n_b, casos_b, nivel_b) = (
                resumos[categoria], resumos[referencia])
            nomes = (("diferenca_pp", "rp_bruta", "rp_ajustada") if prevalencia
                     else ("diferenca_media_bruta", "diferenca_media_ajustada"))
            for medida in nomes:
                do_modelo = medida.endswith("_ajustada")
                gl_medida = gl_modelo if do_modelo else gl
                existe = medida in medidas
                yield {
                    "categoria": categoria, "referencia": referencia, "medida": medida,
                    **self._inferir(medidas.get(medida), medida, gl_medida),
                    "n": n, "n_modelo": (n_modelo if do_modelo else n) if existe else None,
                    "gl": gl_medida if existe else None, "n_categoria": n_a, "n_referencia": n_b,
                    "casos_categoria": casos_a, "casos_referencia": casos_b,
                    "precisao": max(nivel_a, nivel_b, key=["boa", "cautela", "imprecisa"].index),
                }

    def _inferir(self, estimativa, medida, gl):
        """Valor, erro-padrão, IC e p. Nas razões, o erro-padrão é o do logaritmo."""
        if estimativa is None:
            return dict.fromkeys(
                ("estimativa", "erro_padrao", "ic_inf", "ic_sup", "p_valor"), np.nan)
        valor, ep = estimativa.valor[0], self.desenho.erro_padrao(estimativa)[0]
        limites = intervalo(valor, ep, gl, self.confianca)
        p = valor_p(valor, ep, gl)
        numeros = np.array([valor, ep, *limites])
        if medida in RAZOES:
            numeros[[0, 2, 3]] = np.exp(numeros[[0, 2, 3]])
        elif medida == "diferenca_pp":
            numeros = 100 * numeros
        return _nomear("estimativa erro_padrao ic_inf ic_sup", *numeros) | {"p_valor": p}

    # Modelos ---------------------------------------------------------------------

    def indicadoras(self, coluna, dominio, sem=None):
        """Uma coluna de zeros e uns por categoria presente, menos a de referência."""
        presentes = [c for c in self.categorias[coluna] if (dominio & self.igual(coluna, c)).any()]
        if sem is None:
            sem = presentes[0]
        nomes = [c for c in presentes if c != sem]
        return nomes, [self.igual(coluna, c).astype(float) for c in nomes]

    def covariaveis(self, dominio, y, prevalencia, fora=(), ajuste_fino=False):
        """Colunas do ajuste e o domínio com quem tem todas as informações."""
        colunas_ajuste = [v for v in self.plano["grupos"] if v not in fora]
        numericas = []
        if ajuste_fino:
            colunas_ajuste = [
                {"escolaridade_grupo": "escolaridade"}.get(v, v)
                for v in colunas_ajuste if v != "faixa_etaria"
            ]
            if "escolaridade" not in colunas_ajuste:
                colunas_ajuste.append("escolaridade")
            # Centrada e em décadas, para a conta ficar bem condicionada.
            idade = (self.base["idade"].to_numpy(dtype=float) - 45) / 10
            numericas = [idade, idade**2]
        dominio = dominio & self.base[colunas_ajuste].notna().all(axis=1).to_numpy()
        if prevalencia:
            dominio = self._sem_categorias_vazias(dominio, y, colunas_ajuste)
        colunas = list(numericas)
        for nome in colunas_ajuste:
            colunas += self.indicadoras(nome, dominio)[1]
        return colunas, dominio

    def _sem_categorias_vazias(self, dominio, y, colunas):
        """Tira do modelo de Poisson as categorias sem nenhum caso.

        O coeficiente delas seria menos infinito e o valor esperado, zero: não informam
        nada sobre a participação. Tirá-las dá o mesmo resultado, sem erro numérico.
        """
        while True:
            antes = dominio.sum()
            for nome in colunas:
                valores = self.base[nome].to_numpy()
                com_caso = set(valores[dominio & (y > 0)])
                dominio = dominio & self.base[nome].isin(com_caso).to_numpy()
            if dominio.sum() == antes:
                return dominio

    def _ajustado(self, coluna, referencia, alvos, y, no_grupo, prevalencia, fora, ajuste_fino):
        """{categoria: estimativa ajustada} e quem entrou no modelo.

        Sem estimativas, e sem ninguém, se o modelo não puder ser ajustado.
        """
        ninguem = np.zeros(len(y), dtype=bool)
        if prevalencia and not (y[no_grupo & self.igual(coluna, referencia)] > 0).any():
            return {}, ninguem
        ajuste, dominio = self.covariaveis(no_grupo, y, prevalencia, (fora,), ajuste_fino)
        if prevalencia:
            # Uma categoria de participação sem casos também não tem razão definida.
            dominio = self._sem_categorias_vazias(dominio, y, [coluna])
        nomes, expostos = self.indicadoras(coluna, dominio, sem=referencia)
        if not nomes:
            return {}, ninguem
        x = np.column_stack([np.ones(len(y)), *expostos, *ajuste])
        interesse = range(1, 1 + len(nomes))
        resultado = self.desenho.regressao(
            y, x, dominio, "poisson" if prevalencia else "linear", interesse)
        return {
            nome: Estimativa(resultado.valor[[i]], resultado.influencia[:, [i]])
            for i, nome in enumerate(nomes) if nome in alvos
        }, dominio

    # Testes conjuntos --------------------------------------------------------------

    def testar_interacao(self, exposicao, dominio, variavel, desfecho, modelo, escala):
        """A associação é a mesma em todos os grupos da variável?"""
        regra = self.plano["exposicoes"][exposicao]
        y, prevalencia = self.y[desfecho], desfecho == "sintomas"
        partes = {c: self.igual(regra["coluna"], c) for c in self.categorias[regra["coluna"]]}
        exposto = next(c for c in partes if c != regra["referencia"])

        grupos, fora = [], []
        for _, grupo, no_grupo in list(self.subgrupos(dominio, [variavel]))[1:]:
            tem = all((no_grupo & parte & ((y > 0) | (not prevalencia))).any()
                      for parte in partes.values())
            (grupos if tem else fora).append(grupo)
        dominio = dominio & self.base[variavel].isin(grupos).to_numpy()

        if modelo == "bruto" and escala == "diferenca":
            por_grupo = []
            for grupo in grupos:
                a, b = (
                    self.desenho.media(y, dominio & self.igual(variavel, grupo) & partes[c])
                    for c in (exposto, regra["referencia"]))
                por_grupo.append(Estimativa(a.valor - b.valor, a.influencia - b.influencia))
            estimativa = _contrastes(por_grupo)
        elif modelo == "ajustado_separado":
            # Um modelo por grupo, como nas razões publicadas: o ajuste pode mudar com ele.
            por_grupo, no_modelo = [], np.zeros(len(y), dtype=bool)
            for grupo in grupos:
                ajustado, quem = self._ajustado(
                    regra["coluna"], regra["referencia"], [exposto], y,
                    dominio & self.igual(variavel, grupo), prevalencia, variavel, False)
                por_grupo.append(ajustado[exposto])
                no_modelo |= quem
            estimativa, dominio = _contrastes(por_grupo), no_modelo
        else:
            ajuste = []
            if modelo == "ajustado":
                ajuste, dominio = self.covariaveis(dominio, y, prevalencia, (variavel,))
            _, do_grupo = self.indicadoras(variavel, dominio, sem=grupos[0])
            participa = partes[exposto].astype(float)
            produtos = [coluna * participa for coluna in do_grupo]
            x = np.column_stack([np.ones(len(y)), *produtos, participa, *do_grupo, *ajuste])
            estimativa = self.desenho.regressao(
                y, x, dominio, "poisson" if escala == "razao" else "linear",
                range(1, 1 + len(produtos)))
        return self._wald(estimativa, dominio) | {"grupos_fora": ", ".join(fora) or None}

    def testar_categorias(self, exposicao, dominio, desfecho, modelo):
        """Todas as respostas de participação têm o mesmo nível de sintomas?"""
        regra = self.plano["exposicoes"][exposicao]
        y, prevalencia = self.y[desfecho], desfecho == "sintomas"
        ajuste = []
        if modelo == "ajustado":
            ajuste, dominio = self.covariaveis(dominio, y, prevalencia)
        nomes, expostos = self.indicadoras(regra["coluna"], dominio, sem=regra["referencia"])
        x = np.column_stack([np.ones(len(y)), *expostos, *ajuste])
        estimativa = self.desenho.regressao(
            y, x, dominio, "poisson" if prevalencia else "linear", range(1, 1 + len(nomes)))
        return self._wald(estimativa, dominio) | {"grupos_fora": None}

    def _wald(self, estimativa, dominio):
        f, gl1, gl2, p = teste_wald(
            estimativa.valor, self.desenho.covariancia(estimativa.influencia),
            self.desenho.graus_de_liberdade(dominio))
        return {"f": f, "gl_numerador": gl1, "gl_denominador": gl2, "p_valor": p}

    def testes(self, exposicao, dominio, variaveis):
        for variavel in variaveis:
            for desfecho, modelo, escala in (
                ("sintomas", "bruto", "razao"), ("sintomas", "ajustado", "razao"),
                ("sintomas", "bruto", "diferenca"),
                ("phq9", "bruto", "diferenca"), ("phq9", "ajustado", "diferenca"),
            ):
                yield {"desfecho": desfecho, "tipo": "interacao", "variavel": variavel,
                       "modelo": modelo, "escala": escala} | self.testar_interacao(
                           exposicao, dominio, variavel, desfecho, modelo, escala)


def _contrastes(por_grupo):
    """Cada grupo menos o primeiro."""
    primeiro, *outros = por_grupo
    return Estimativa(np.concatenate([x.valor - primeiro.valor for x in outros]),
                      np.hstack([x.influencia - primeiro.influencia for x in outros]))


def _motivo_sem_ic(p, gl):
    """Por que a prevalência não tem intervalo; None quando tem."""
    if p in (0, 1):
        return "nenhum caso na amostra" if p == 0 else "todos são casos na amostra"
    # Uma UPA só em cada estrato: não há com o que comparar para medir a variação.
    return "uma UPA por estrato (zero graus de liberdade)" if gl < 1 else None


def _nomear(nomes, *valores):
    return {nome: float(valor) for nome, valor in zip(nomes.split(), valores, strict=True)}


# Montagem das tabelas ----------------------------------------------------------


def calcular(base, categorias, plano, processos=1):
    """Todas as tabelas, exatas, como DataFrames do pandas. Não usa Spark.

    Não podem ser gravadas assim: antes passam por sigilo.publicar.

    base: ouro.base_analitica. categorias: {variável: valores na ordem de exibição}.
    processos: 2 calcula os dois anos ao mesmo tempo. O resultado é o mesmo.
    """
    _conferir(base, categorias, plano)
    por_ano = [(dados, categorias, plano) for _, dados in base.groupby("ano")]
    if processos > 1:
        # "spawn": processos novos, que não herdam a ligação com o Java.
        with ProcessPoolExecutor(processos, get_context("spawn")) as executor:
            partes = list(executor.map(_calcular_ano, *zip(*por_ano)))
    else:
        partes = [_calcular_ano(*argumentos) for argumentos in por_ano]
    prevalencias, associacoes, testes, literatura = (
        [linha for parte in partes for linha in parte[i]] for i in range(4))

    associacoes = _com_q(associacoes, ["amostra", "agrupamento", "desfecho", "medida"])
    testes = _com_q(testes, ["amostra", "agrupamento", "desfecho", "tipo", "modelo", "escala"],
                    a_parte="faixa_etaria")
    tabelas = {
        "analise_prevalencia": pd.DataFrame(prevalencias),
        "analise_associacao": associacoes,
        "analise_testes": testes,
        "analise_comparacoes": contar_comparacoes(associacoes),
        "analise_sensibilidade": resumir_sensibilidade(associacoes),
        "analise_literatura": pd.DataFrame(literatura, columns=colunas("analise_literatura")),
    }
    return {nome: tabela[colunas(nome)] for nome, tabela in tabelas.items()}


def _calcular_ano(dados, categorias, plano):
    """Linhas de prevalência, associação, testes e literatura de um ano."""
    prevalencias, associacoes, testes = [], [], []
    ano = Ano(dados, plano, categorias)
    for amostra, contas, dominio in _amostras(ano, dados):
        principal = amostra == PRINCIPAL
        chave = {"ano": ano.numero, "amostra": amostra}
        if principal:
            prevalencias += [
                chave | {"agrupamento": "nenhum", "participacao": TOTAL,
                         "variavel": variavel, "grupo": grupo}
                | contas.descrever(no_grupo, no_grupo)
                for variavel, grupo, no_grupo in contas.subgrupos(dominio)
            ]
        for exposicao in plano["exposicoes"] if principal else [PRINCIPAL]:
            chave["agrupamento"] = exposicao
            fino = amostra == "ajuste_fino"
            novas = [chave | x for x in contas.associacoes(exposicao, dominio, fino)]
            if fino:
                # O ajuste não muda as prevalências nem as medidas brutas.
                associacoes += [x for x in novas if x["medida"].endswith("_ajustada")]
                continue
            associacoes += novas
            prevalencias += [chave | x for x in contas.prevalencias(exposicao, dominio)]
            if exposicao == "seis_categorias":
                testes += [
                    chave | {"desfecho": desfecho, "tipo": "categorias", "variavel": TOTAL,
                             "modelo": modelo,
                             "escala": "razao" if desfecho == "sintomas" else "diferenca"}
                    | contas.testar_categorias(exposicao, dominio, desfecho, modelo)
                    for desfecho in plano["desfechos"] for modelo in ("bruto", "ajustado")
                ]
            else:
                variaveis = plano["grupos"] if principal else ["faixa_etaria"]
                testes += [chave | x for x in contas.testes(exposicao, dominio, variaveis)]
            if principal and exposicao == PRINCIPAL:
                # Acrescentado depois da revisão, para comparar com o modelo conjunto.
                testes.append(chave | {
                    "desfecho": "sintomas", "tipo": "interacao", "variavel": "faixa_etaria",
                    "modelo": "ajustado_separado", "escala": "razao"}
                    | contas.testar_interacao(exposicao, dominio, "faixa_etaria", "sintomas",
                                              "ajustado_separado", "razao"))
    return prevalencias, associacoes, testes, comparar_literatura(ano)


def _conferir(base, categorias, plano):
    """Para antes de calcular se um valor não estiver no plano ou nas categorias."""
    exposicoes = [regra["coluna"] for regra in plano["exposicoes"].values()]
    for coluna in (*plano["grupos"], "escolaridade", *exposicoes):
        estranhos = set(base[coluna].dropna()) - set(categorias.get(coluna, ()))
        if estranhos:
            raise ErroPipeline(f"{coluna}: valores sem categoria: {sorted(estranhos)}")
    for nome in (*exposicoes, *(regra["coluna"] for regra in plano["desfechos"].values())):
        if base.loc[base["na_analise"], nome].isna().any():
            raise ErroPipeline(f"{nome}: há pessoas na análise sem valor")


def _amostras(ano, dados):
    """A análise principal e cada sensibilidade: (nome, contas do ano, domínio)."""
    yield PRINCIPAL, ano, ano.analise
    yield "so_proprio", ano, ano.analise & ano.igual("quem_respondeu", "proprio")
    yield "ajuste_fino", ano, ano.analise
    sem_pos = Ano(dados, ano.plano, ano.categorias, pos_estratificar=False)
    yield "sem_pos_estratificacao", sem_pos, sem_pos.analise
    peso = np.where(ano.analise, ano.desenho.peso, 0)
    yield "sem_maior_peso", ano, ano.analise & (peso < peso.max())


def _com_q(linhas, familia, a_parte=None):
    """Acrescenta o q de Benjamini e Hochberg, calculado nos dois anos juntos.

    O total e a variável `a_parte` são perguntas à parte: não entram na família dos
    subgrupos e ficam sem q.
    """
    tabela = pd.DataFrame(linhas)
    tabela["q_valor"] = np.nan
    entra = ~tabela["variavel"].isin([TOTAL, a_parte]) & tabela["p_valor"].notna()
    for _, indices in tabela[entra].groupby(familia).groups.items():
        tabela.loc[indices, "q_valor"] = benjamini_hochberg(tabela.loc[indices, "p_valor"])
    return tabela


def contar_comparacoes(associacoes):
    """Quantos testes em cada família e quantos ficam abaixo de 0,05, em cada sentido."""
    dados = associacoes.copy()
    tem = dados["p_valor"].notna()
    dados["nivel"] = np.where(dados["variavel"] == TOTAL, "total", "subgrupos")
    nulo = np.where(dados["medida"].isin(RAZOES), 1.0, 0.0)
    menos = dados["estimativa"] < nulo
    dados["testes"], dados["nao_estimaveis"] = tem, ~tem
    for medida in ("p", "q"):
        abaixo = dados[f"{medida}_valor"] < 0.05
        dados[f"{medida}_menor_005_a_menos"] = abaixo & menos
        dados[f"{medida}_menor_005_a_mais"] = abaixo & ~menos
    dados["imprecisas"] = tem & (dados["precisao"] == "imprecisa")
    chave = ["amostra", "agrupamento", "desfecho", "medida", "nivel"]
    tabela = dados.groupby(chave, sort=False)[
        ["testes", "p_menor_005_a_menos", "p_menor_005_a_mais", "q_menor_005_a_menos",
         "q_menor_005_a_mais", "imprecisas", "nao_estimaveis"]].sum()
    tabela.insert(1, "esperados_ao_acaso", 0.05 * tabela["testes"])
    return tabela.reset_index()


def resumir_sensibilidade(associacoes):
    """Quanto as razões mudam em cada repetição, com os dois anos e vários grupos juntos."""
    chave = ["ano", "variavel", "grupo", "medida"]
    dados = associacoes[(associacoes["agrupamento"] == PRINCIPAL)
                        & associacoes["medida"].isin(RAZOES)]
    principal = dados[dados["amostra"] == PRINCIPAL].set_index(chave)
    linhas = []
    for amostra, repeticao in dados[dados["amostra"] != PRINCIPAL].groupby("amostra", sort=False):
        pares = repeticao.set_index(chave)[["estimativa", "p_valor"]].join(
            principal[["estimativa", "p_valor"]], rsuffix="_principal").dropna().reset_index()
        pares["conjunto"] = np.where(pares["variavel"].isin([TOTAL, "faixa_etaria"]),
                                     "total e faixas etárias", "outros subgrupos")
        for (conjunto, medida), parte in pares.groupby(["conjunto", "medida"], sort=False):
            linhas.append({
                "amostra": amostra, "conjunto": conjunto, "medida": medida,
                "comparadas": len(parte),
                "maior_mudanca": (parte["estimativa"] - parte["estimativa_principal"]).abs().max(),
                "cruzam_005": int(((parte["p_valor"] < 0.05)
                                   != (parte["p_valor_principal"] < 0.05)).sum()),
            })
    return pd.DataFrame(linhas, columns=colunas("analise_sensibilidade"))


def comparar_literatura(ano):
    """Os números publicados ao lado dos nossos, com o corte e o filtro de cada artigo."""
    linhas = []
    for estudo, regra in ano.plano["literatura"].items():
        publicado = regra["publicado"].get(ano.numero)
        if publicado is None:
            continue
        do_artigo = ano.numero in regra["so_proprio"]
        linhas += _comparar_estudo(ano, estudo, regra, publicado, do_artigo)
        if regra.get("testar_outro_filtro"):
            linhas += _comparar_estudo(ano, estudo, regra, publicado, not do_artigo, False)
    return linhas


def _comparar_estudo(ano, estudo, regra, publicado, so_proprio, filtro_do_artigo=True):
    """Com o outro filtro de quem respondeu, só as prevalências de homens e mulheres juntos."""
    linhas = []
    exposicao = ano.plano["exposicoes"][regra["exposicao"]]
    dominio = ano.analise.copy()
    for coluna, valor in regra["filtro"].items():
        dominio &= ano.igual(coluna, valor)
    if so_proprio:
        dominio &= ano.igual("quem_respondeu", "proprio")

    def linha(medida, sexo, participacao, valores, projeto, n, casas,
              simetrico=(np.nan, np.nan)):
        igual = [round(p, casas) == v for p, v in zip(projeto, valores, strict=True)]
        return {
            "estudo": estudo, "fonte": regra["fonte"], "ano": ano.numero, "medida": medida,
            "sexo": sexo, "participacao": participacao,
            "quem_respondeu": "proprio" if so_proprio else "todos",
            "filtro_do_artigo": filtro_do_artigo,
            "n_publicado": publicado["n"] if (sexo, participacao) == (TODOS, TOTAL) else None,
            "n_projeto": n,
            **_nomear("publicado publicado_ic_inf publicado_ic_sup", *valores),
            **_nomear("projeto projeto_ic_inf projeto_ic_sup", *projeto),
            **_nomear("projeto_ic_simetrico_inf projeto_ic_simetrico_sup", *simetrico),
            "valor_igual": igual[0], "ic_igual": all(igual[1:]),
        }

    for item in publicado["prevalencia"]:
        parte, sexo = dominio, item.get("sexo", TODOS)
        if sexo != TODOS and not filtro_do_artigo:
            continue
        if sexo != TODOS:
            parte = parte & ano.igual("sexo", sexo)
        if item["participacao"] != TOTAL:
            parte = parte & ano.igual(exposicao["coluna"], item["participacao"])
        nosso = ano.descrever(parte, parte)
        linhas.append(linha(
            "prevalencia_pct", sexo, item["participacao"], item["valor"],
            [nosso[c] for c in ("prevalencia_pct", "ic_inf", "ic_sup")], nosso["n"], 1,
            # O estudo de jovens parece usar o intervalo simétrico.
            intervalo(nosso["prevalencia_pct"], nosso["erro_padrao_pp"],
                      ano.desenho.graus_de_liberdade(parte), ano.confianca)))
    razoes = publicado.get("razao_infrequente_frequente", {})
    if razoes and filtro_do_artigo:
        comparadas = {
            x["medida"]: x for x in ano.comparar(
                exposicao["coluna"], exposicao["referencia"], "sintomas", dominio,
                fora_do_ajuste=next(iter(regra["filtro"])))
        }
        for medida, valores in razoes.items():
            nossa = comparadas[medida]
            linhas.append(linha(
                medida, TODOS, "infrequente / frequente", valores,
                # Inverter a razão troca os limites de lugar.
                [1 / nossa[c] for c in ("estimativa", "ic_sup", "ic_inf")],
                nossa["n"], 2))
    return linhas


# Gravação ------------------------------------------------------------------------


def colunas(tabela):
    return [parte.split()[0] for parte in ESQUEMAS[tabela].split(",")]


def _para_spark(spark, dados, esquema):
    # NaN vira nulo: em uma coluna numérica do Delta, os dois são coisas diferentes.
    objetos = dados.astype(object)
    linhas = objetos.where(objetos.notna(), None).values.tolist()
    inteiras = [parte.split()[1] in ("int", "long") for parte in esquema.split(",")]
    linhas = [
        tuple(int(v) if inteira and v is not None else v
              for v, inteira in zip(linha, inteiras, strict=True))
        for linha in linhas
    ]
    return spark.createDataFrame(linhas, " ".join(esquema.split()))


def gravar_csv(dados, esquema, arquivo):
    """Os valores já vêm arredondados. O formato só evita escrever 0.30000000000000004."""
    dados = dados.copy()
    for parte in esquema.split(","):
        nome, tipo = parte.split()
        if tipo in ("int", "long"):
            dados[nome] = dados[nome].astype("Int64")
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    dados.to_csv(arquivo, index=False, float_format="%.6g", lineterminator="\n",
                 encoding="utf-8")


def executar(spark, config, processos=1):
    """Calcula e grava tudo. No Databricks, é a função a chamar depois do pipeline."""
    plano = carregar_plano(config)
    base = ler(spark, config, "ouro", ouro.BASE).toPandas()
    lista = ler(spark, config, "ouro", ouro.CATEGORIAS).toPandas().sort_values("ordem")
    categorias = lista.groupby("variavel")["valor"].agg(list).to_dict()

    tabelas = sigilo.publicar(calcular(base, categorias, plano, processos), base, plano)
    pasta = config["caminhos"]["resultados"]
    for nome, dados in tabelas.items():
        gravar(spark, _para_spark(spark, dados, ESQUEMAS[nome]), config, "ouro", nome)
        gravar_csv(dados, ESQUEMAS[nome], pasta / f"{nome}.csv")
        print(f"[gravada]   {nome_tabela(config, 'ouro', nome)}: {len(dados)} linhas")
    # Lê de volta os CSVs: assim o resumo e os arquivos versionados nunca divergem.
    versionadas = {nome: pd.read_csv(pasta / f"{nome}.csv") for nome in tabelas}
    (pasta / "resumo.md").write_text(resumo.montar(versionadas, plano), encoding="utf-8")
    return tabelas


def main():
    inicio = time.monotonic()
    config = carregar_config()
    spark = obter_spark(config)
    try:
        conteudo = conferir_variaveis.carregar_variaveis(config["caminhos"]["variaveis"])
        erros = conferir_variaveis.conferir_regras(conteudo)
        if erros:
            raise ErroPipeline("regras diferentes do previsto: " + "; ".join(erros))
        executar(spark, config, processos=2)
    except (ErroPipeline, ErroEstimacao) as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    finally:
        spark.stop()
    print(f"Análise concluída em {time.monotonic() - inicio:.0f} s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
