"""Dashboard interativo (Streamlit) para explorar os resultados da camada ouro.

Uso local (sem abrir navegador):
    .venv/bin/streamlit run app.py --server.headless true --browser.gatherUsageStats false

Lê SOMENTE as tabelas publicadas da camada ouro via `ler_sem_spark` (sem Spark/Java).
Nenhuma estimativa é recalculada a partir de microdados, preservando integralmente as
regras de sigilo definidas em `src/sigilo.py`.
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.dashboard_dados import (
    FONTE_PADRAO,
    ROTULOS_AGRUPAMENTOS,
    ROTULOS_AMOSTRAS,
    ROTULOS_DESFECHOS,
    ROTULOS_VARIAVEIS,
    carregar_tabelas_dashboard,
    diagnosticar_disponibilidade,
    filtrar_associacao,
    filtrar_prevalencia,
    formatar_contagem_sigilo,
    grafico_interativo_associacao,
    grafico_interativo_prevalencia,
    listar_grupos,
    tabela_associacao_formatada,
    tabela_prevalencia_formatada,
)
from src.resumo import com_ic, numero, probabilidade

st.set_page_config(
    page_title="Participação religiosa e sintomas depressivos — PNS 2013/2019",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def _obter_dados():
    return carregar_tabelas_dashboard()


def _bloco_avisos_metodologicos():
    st.info(
        "**Cuidados essenciais de leitura:** "
        "Estes resultados vêm de inquéritos transversais (um retrato de cada ano) e mostram "
        "**associação, nunca relação de causa e efeito** — pessoas com sintomas depressivos podem "
        "deixar de frequentar atividades coletivas. "
        "**A PNS não informa a religião da pessoa**: mede apenas a frequência em atividades "
        "religiosas coletivas (que também envolvem convívio comunitário). "
        "O PHQ-9 (≥ 10) é um instrumento de rastreio nas últimas duas semanas, não um diagnóstico clínico. "
        "As edições de **2013 e 2019 são analisadas separadamente** e não medem tendência."
    )


def _exibir_alertas_precisao(df_prev, df_assoc):
    sem_ic = pd.DataFrame()
    if not df_prev.empty and "motivo_sem_ic" in df_prev.columns:
        sem_ic = df_prev[
            df_prev["motivo_sem_ic"].notna() & (df_prev["motivo_sem_ic"].astype(str).str.strip() != "")
        ]
    if not sem_ic.empty:
        itens = ", ".join(
            f"{int(r['ano'])} — {r['grupo']} ({r['participacao']}: {r['motivo_sem_ic']})"
            for _, r in sem_ic.iterrows()
        )
        st.error(
            "**Estimativa sem intervalo de confiança (não deve ser usada):** " + itens + "."
        )

    imprecisas = set()
    cautela = set()
    for df in (df_prev, df_assoc):
        if df.empty or "precisao" not in df.columns:
            continue
        for _, r in df[df["precisao"] == "imprecisa"].iterrows():
            imprecisas.add(f"{int(r['ano'])} — {r['grupo']}")
        for _, r in df[df["precisao"] == "cautela"].iterrows():
            cautela.add(f"{int(r['ano'])} — {r['grupo']}")

    if imprecisas:
        st.warning(
            "**Estimativas marcadas como imprecisas** (< 30 casos na amostra ou CV > 30%): "
            + ", ".join(sorted(imprecisas))
            + ". Interprete com máxima reserva."
        )
    if cautela:
        st.warning(
            "**Estimativas com aviso de cautela** (CV > 15%): "
            + ", ".join(sorted(cautela))
            + "."
        )


def _renderizar_kpis(df_assoc, anos, desfecho):
    if df_assoc.empty:
        return
    med_bruta = "rp_bruta" if desfecho == "sintomas" else "diferenca_media_bruta"
    med_aj = "rp_ajustada" if desfecho == "sintomas" else "diferenca_media_ajustada"
    rot_bruta = "RP bruta (IC 95%)" if desfecho == "sintomas" else "Dif. média bruta (IC 95%)"
    rot_aj = "RP ajustada (IC 95%)" if desfecho == "sintomas" else "Dif. média ajustada (IC 95%)"

    # Só mostra cartões resumidos quando há um único grupo e uma única comparação por ano
    if df_assoc["grupo"].nunique() != 1 or df_assoc["categoria"].nunique() != 1:
        return

    cols = st.columns(len(anos) * 2)
    idx = 0
    for ano in anos:
        sub = df_assoc[df_assoc["ano"] == ano]
        rb = sub[sub["medida"] == med_bruta]
        ra = sub[sub["medida"] == med_aj]

        val_b = "–"
        ajuda_b = None
        if not rb.empty:
            r = rb.iloc[0]
            val_b = (
                "não estimável"
                if pd.isna(r["estimativa"])
                else com_ic(r["estimativa"], r["ic_inf"], r["ic_sup"], 2)
            )
            ajuda_b = f"n ≈ {formatar_contagem_sigilo(r['n'])} (arredondado à dezena) | precisão: {r['precisao']}"

        val_a = "–"
        ajuda_a = None
        if not ra.empty:
            r = ra.iloc[0]
            val_a = (
                "não estimável"
                if pd.isna(r["estimativa"])
                else com_ic(r["estimativa"], r["ic_inf"], r["ic_sup"], 2)
            )
            q_txt = f" | q = {probabilidade(r['q_valor'])}" if pd.notna(r["q_valor"]) else ""
            ajuda_a = (
                f"n no modelo ≈ {formatar_contagem_sigilo(r['n_modelo'])} | "
                f"p = {probabilidade(r['p_valor'])}{q_txt}"
            )

        with cols[idx]:
            st.metric(f"PNS {ano} — {rot_bruta}", val_b, help=ajuda_b)
            if ajuda_b:
                st.caption(ajuda_b)
        with cols[idx + 1]:
            st.metric(f"PNS {ano} — {rot_aj}", val_a, help=ajuda_a)
            if ajuda_a:
                st.caption(ajuda_a)
        idx += 2


def main():
    st.title("Participação religiosa coletiva e sintomas depressivos no Brasil")
    st.caption(
        "Pesquisa Nacional de Saúde (PNS 2013 e 2019) — adultos de 18 anos ou mais, "
        "com desenho amostral complexo e proteção de sigilo (`ouro.analise_*`)."
    )
    _bloco_avisos_metodologicos()

    try:
        dados = _obter_dados()
    except FileNotFoundError as erro:
        st.error(str(erro))
        return

    # Barra lateral de filtros
    st.sidebar.header("Filtros")
    opcao_ano = st.sidebar.radio(
        "Ano da PNS",
        options=["2013 e 2019 (separados)", "2013", "2019"],
        index=0,
        key="filtro_ano",
    )
    anos = [2013, 2019] if opcao_ano.startswith("2013 e") else [int(opcao_ano)]

    variavel = st.sidebar.selectbox(
        "Variável / grupo",
        options=list(ROTULOS_VARIAVEIS.keys()),
        format_func=lambda v: ROTULOS_VARIAVEIS[v],
        index=1,  # Idade por padrão (pergunta central do projeto)
        key="filtro_variavel",
    )

    grupos_disponiveis = listar_grupos(dados["categorias"], variavel)
    if variavel == "total":
        grupo_selecionado = "Todos"
    else:
        grupo_selecionado = st.sidebar.selectbox(
            "Categoria específica",
            options=["Todos os grupos", *grupos_disponiveis],
            index=0,
            key="filtro_grupo",
        )

    agrupamento = st.sidebar.selectbox(
        "Agrupamento de participação",
        options=list(ROTULOS_AGRUPAMENTOS.keys()),
        format_func=lambda a: ROTULOS_AGRUPAMENTOS[a],
        index=0,
        key="filtro_agrupamento",
    )

    desfecho = st.sidebar.selectbox(
        "Desfecho (PHQ-9)",
        options=list(ROTULOS_DESFECHOS.keys()),
        format_func=lambda d: ROTULOS_DESFECHOS[d],
        index=0,
        key="filtro_desfecho",
    )

    amostra = st.sidebar.selectbox(
        "Amostra / sensibilidade",
        options=list(ROTULOS_AMOSTRAS.keys()),
        format_func=lambda s: ROTULOS_AMOSTRAS[s],
        index=0,
        key="filtro_amostra",
    )

    st.sidebar.divider()
    st.sidebar.caption(
        "Leitura exclusiva da camada **ouro** (Delta Lake via `deltalake`, sem Spark). "
        "Contagens arredondadas à dezena; valores de 1 a 9 e variáveis que isolariam "
        "menos de 10 pessoas ficam suprimidos conforme `src/sigilo.py`."
    )

    aba_explorar, aba_testes, aba_sens_lit = st.tabs([
        "Explorar associações e prevalências",
        "Interação e comparações múltiplas",
        "Sensibilidade e literatura",
    ])

    # ---- Aba 1: Explorar ----
    with aba_explorar:
        avisos_sigilo, avisos_plano = diagnosticar_disponibilidade(
            dados, anos, amostra, agrupamento, variavel, desfecho
        )
        for aviso in avisos_sigilo:
            st.warning(aviso)
        for aviso in avisos_plano:
            st.info(aviso)

        df_prev = filtrar_prevalencia(
            dados, anos, amostra, agrupamento, variavel, grupo_selecionado
        )
        df_assoc = filtrar_associacao(
            dados, anos, amostra, agrupamento, variavel, desfecho, grupo_selecionado
        )

        _exibir_alertas_precisao(df_prev, df_assoc)
        _renderizar_kpis(df_assoc, anos, desfecho)

        st.subheader("Associação (bruta e ajustada, IC 95%)")
        if df_assoc.empty:
            st.info("Não há estimativas de associação publicadas para a combinação selecionada.")
        else:
            fig_assoc = grafico_interativo_associacao(df_assoc, anos, desfecho, variavel)
            if fig_assoc is not None:
                st.pyplot(fig_assoc, width="stretch")
                plt.close(fig_assoc)
            st.dataframe(
                tabela_associacao_formatada(df_assoc),
                width="stretch",
                hide_index=True,
            )

        st.subheader(
            "Prevalência por frequência (eixo a partir de 0%)"
            if desfecho == "sintomas"
            else "Pontuação média do PHQ-9 por frequência"
        )
        if df_prev.empty:
            st.info("Não há estimativas de prevalência/média publicadas para a combinação selecionada.")
        else:
            fig_prev = grafico_interativo_prevalencia(df_prev, anos, desfecho)
            if fig_prev is not None:
                st.pyplot(fig_prev, width="stretch")
                plt.close(fig_prev)
            st.dataframe(
                tabela_prevalencia_formatada(df_prev, desfecho),
                width="stretch",
                hide_index=True,
            )

    # ---- Aba 2: Interação e comparações múltiplas ----
    with aba_testes:
        st.subheader("A associação muda entre subgrupos? (Testes de Wald conjuntos)")
        st.caption(
            "Ver um grupo com IC que exclui 1 e outro com IC que inclui 1 não prova diferença "
            "entre eles. O teste conjunto avalia se a associação varia entre as categorias da variável. "
            "Idade é o teste principal; as demais variáveis são exploratórias (com correção q de Benjamini-Hochberg)."
        )
        testes = dados["analise_testes"]
        t_filt = testes[
            testes["ano"].isin(anos)
            & (testes["amostra"] == (amostra if amostra in testes["amostra"].unique() else "principal"))
            & (testes["desfecho"] == desfecho)
        ].copy()
        if t_filt.empty:
            st.info("Sem testes conjuntos para os filtros selecionados.")
        else:
            t_exibir = pd.DataFrame({
                "Ano": t_filt["ano"].astype(int),
                "Agrupamento": t_filt["agrupamento"].map(
                    lambda a: ROTULOS_AGRUPAMENTOS.get(a, a)
                ),
                "Variável": t_filt["variavel"].map(lambda v: ROTULOS_VARIAVEIS.get(v, v)),
                "Tipo": t_filt["tipo"],
                "Modelo": t_filt["modelo"],
                "Escala": t_filt["escala"],
                "F": t_filt["f"].map(lambda x: numero(x, 2)),
                "p": t_filt["p_valor"].map(probabilidade),
                "q (BH)": t_filt["q_valor"].map(lambda x: probabilidade(x) if pd.notna(x) else "–"),
            })
            st.dataframe(t_exibir, width="stretch", hide_index=True)

        st.subheader("Comparações múltiplas por família de testes")
        st.caption(
            "Com 54 testes nos subgrupos (27 em cada ano), cerca de 2,7 ficariam com p < 0,05 "
            "apenas por acaso se não houvesse diferença alguma. A coluna q < 0,05 aplica a correção "
            "de Benjamini-Hochberg."
        )
        comp = dados["analise_comparacoes"]
        c_filt = comp[
            (comp["amostra"] == (amostra if amostra in comp["amostra"].unique() else "principal"))
            & (comp["desfecho"] == desfecho)
            & (comp["nivel"] == "subgrupos")
        ].copy()
        if not c_filt.empty:
            c_exibir = pd.DataFrame({
                "Agrupamento": c_filt["agrupamento"].map(
                    lambda a: ROTULOS_AGRUPAMENTOS.get(a, a)
                ),
                "Medida": c_filt["medida"],
                "Testes": c_filt["testes"].astype(int),
                "Esperados ao acaso (5%)": c_filt["esperados_ao_acaso"].map(lambda x: numero(x, 1)),
                "p < 0,05 (menos sint.)": c_filt["p_menor_005_a_menos"].astype(int),
                "p < 0,05 (mais sint.)": c_filt["p_menor_005_a_mais"].astype(int),
                "q < 0,05 (menos sint.)": c_filt["q_menor_005_a_menos"].astype(int),
                "q < 0,05 (mais sint.)": c_filt["q_menor_005_a_mais"].astype(int),
                "Imprecisas": c_filt["imprecisas"].astype(int),
                "Não estimáveis": c_filt["nao_estimaveis"].astype(int),
            })
            st.dataframe(c_exibir, width="stretch", hide_index=True)

    # ---- Aba 3: Sensibilidade e literatura ----
    with aba_sens_lit:
        st.subheader("Síntese das análises de sensibilidade")
        st.caption(
            "A repetição sem a entrevista de maior peso difere da amostra principal em apenas uma "
            "pessoa por ano; por sigilo (`src/sigilo.py`), ela aparece somente nesta síntese agregada."
        )
        sens = dados["analise_sensibilidade"].copy()
        rot_sens = {
            **ROTULOS_AMOSTRAS,
            "sem_maior_peso": "Sem a entrevista de maior peso do ano (somente síntese)",
        }
        s_exibir = pd.DataFrame({
            "Sensibilidade": sens["amostra"].map(lambda a: rot_sens.get(a, a)),
            "Conjunto de grupos": sens["conjunto"],
            "Medida": sens["medida"].map(lambda m: "RP bruta" if m == "rp_bruta" else "RP ajustada"),
            "RP comparadas": sens["comparadas"].astype(int),
            "Maior mudança na RP": sens["maior_mudanca"].map(lambda x: numero(x, 2)),
            "Cruzam p = 0,05": sens["cruzam_005"].astype(int),
        })
        st.dataframe(s_exibir, width="stretch", hide_index=True)

        st.subheader("Comparação com a literatura publicada na PNS")
        st.caption(
            "Usando o corte que reproduz a distribuição publicada (pelo menos 2 a 3 vezes por mês). "
            "Das 25 estimativas com o filtro de cada artigo, 24 são iguais após arredondamento. "
            "A única diferença é a RP ajustada dos idosos (1,47 vs. 1,20), porque o artigo ajusta "
            "também por saúde percebida, doenças, fumo, exercício e apoio social."
        )
        lit = dados["analise_literatura"].copy()
        so_filtro = st.checkbox(
            "Mostrar apenas o filtro que reproduz o n de cada artigo",
            value=True,
            key="lit_so_filtro",
        )
        if so_filtro:
            lit = lit[lit["filtro_do_artigo"].astype(bool)]
        l_exibir = pd.DataFrame({
            "Estudo": lit["estudo"].map(lambda e: "Idosos (60+)" if e == "idosos" else "Jovens (18–24)"),
            "Ano": lit["ano"].astype(int),
            "Medida": lit["medida"],
            "Sexo": lit["sexo"],
            "Participação": lit["participacao"],
            "Quem respondeu": lit["quem_respondeu"],
            "n projeto": lit["n_projeto"].map(lambda x: numero(x, 0) if pd.notna(x) else "–"),
            "Publicado (IC 95%)": lit.apply(
                lambda r: com_ic(
                    r["publicado"], r["publicado_ic_inf"], r["publicado_ic_sup"],
                    1 if r["medida"] == "prevalencia_pct" else 2,
                ),
                axis=1,
            ),
            "Projeto (IC 95%)": lit.apply(
                lambda r: com_ic(
                    r["projeto"], r["projeto_ic_inf"], r["projeto_ic_sup"],
                    1 if r["medida"] == "prevalencia_pct" else 2,
                ),
                axis=1,
            ),
            "Valor igual?": lit["valor_igual"].map(lambda v: "sim" if v else "não"),
        })
        st.dataframe(l_exibir, width="stretch", hide_index=True)

    st.divider()
    st.caption(f"Fonte: {FONTE_PADRAO}. Projeto sem fins normativos: apresenta resultados nulos, positivos e contrários com o mesmo destaque.")


if __name__ == "__main__":
    main()
