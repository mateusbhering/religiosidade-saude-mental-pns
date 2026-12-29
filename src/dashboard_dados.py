"""Camada de dados, filtros e gráficos interativos para o dashboard Streamlit.

Lê SOMENTE as tabelas publicadas da camada ouro via `ler_sem_spark` (sem Spark/Java
e sem acessar `ouro.base_analitica`: nada aqui vai além do que `src/sigilo.py` liberou).
"""

import os

from src.config import RAIZ, carregar_config
from src.graficos import (
    COR_AMBAR,
    COR_AZUL,
    COR_CINZA,
    COR_FUNDO_FAIXA,
    COR_GRADE,
    COR_LARANJA,
    COR_REF,
    COR_SUBTEXTO,
    COR_TEXTO,
    FONTE_PADRAO,
    ROTULOS_CURTOS_GRUPO,
    ROTULOS_VARIAVEIS,
    _aplicar_estilo_base,
    _desenhar_ponto_ic,
    _limpar_eixo,
    carregar_dados_ouro,
)
from src.resumo import com_ic, numero, p_com_sinal, probabilidade

_CACHE_MPL = RAIZ / ".cache" / "matplotlib"
_CACHE_MPL.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_CACHE_MPL))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FixedFormatter, FixedLocator  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROTULOS_AGRUPAMENTOS = {
    "principal": "Principal: pelo menos 1x por semana",
    "alternativo": "Alternativo: pelo menos 2 a 3x por mês",
    "alguma_vez": "Complementar: pelo menos 1x no ano",
    "seis_categorias": "Seis respostas originais",
}

ROTULOS_AMOSTRAS = {
    "principal": "Resultado principal",
    "so_proprio": "Só respostas da própria pessoa",
    "ajuste_fino": "Ajuste fino (idade contínua e 7 níveis de escolaridade)",
    "sem_pos_estratificacao": "Erro-padrão sem pós-estratificação",
}

ROTULOS_DESFECHOS = {
    "sintomas": "Sintomas depressivos (PHQ-9 ≥ 10)",
    "phq9": "Pontuação média do PHQ-9 (0 a 27)",
}

ROTULOS_PARTICIPACAO = {
    "frequente": "Frequente",
    "infrequente": "Infrequente",
    "participa": "Participa (≥ 1x/ano)",
    "nao_participa": "Não participa",
    "total": "Total",
}

# A média do PHQ-9 usa toda pessoa do grupo, e não só os casos: o mínimo é de pessoas.
CRITERIO_IMPRECISA = {
    "sintomas": "< 30 casos ou CV > 30%",
    "phq9": "< 30 pessoas ou CV > 30%",
}

# Marcas do eixo da RP. Só aparecem as que cabem nos limites de cada gráfico.
MARCAS_RP = (0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.85, 1.0, 1.2, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0)

ROTULOS_MEDIDAS = {
    "prevalencia_pct": "Prevalência (%)",
    "diferenca_pp": "Diferença (p.p.)",
    "rp_bruta": "RP bruta",
    "rp_ajustada": "RP ajustada",
    "diferenca_media_bruta": "Diferença média bruta (pontos)",
    "diferenca_media_ajustada": "Diferença média ajustada (pontos)",
}


def ajuda_rp_ajustada(linha):
    """n, p e q da medida ajustada, para o cartão de resumo."""
    q = f" | {p_com_sinal(linha['q_valor'], 'q')}" if pd.notna(linha["q_valor"]) else ""
    return (f"n no modelo ≈ {formatar_contagem_sigilo(linha['n_modelo'])} | "
            f"{p_com_sinal(linha['p_valor'])}{q}")


def carregar_tabelas_dashboard(config=None):
    """Carrega todas as tabelas analíticas da camada ouro sem usar Spark."""
    return carregar_dados_ouro(config or carregar_config())


def listar_grupos(categorias_df, variavel):
    """Devolve as categorias na ordem oficial de `ouro.categorias` (sem 15 a 17 anos)."""
    if variavel == "total":
        return ["Todos"]
    sub = categorias_df[categorias_df["variavel"] == variavel].sort_values("ordem")
    return [g for g in sub["valor"].tolist() if g != "15 a 17 anos"]


def formatar_contagem_sigilo(valor):
    """Formata contagens arredondadas à dezena; NaN indica < 10 (omitido por sigilo)."""
    if pd.isna(valor):
        return "< 10 (omitido)"
    return numero(float(valor), 0)


def formatar_populacao(valor):
    if pd.isna(valor):
        return "–"
    return f"{numero(float(valor) / 1_000_000, 2)} mi"


def rotulo_precisao(nivel, desfecho):
    """A classificação com o critério, que muda conforme o desfecho."""
    return {
        "boa": "Boa",
        "cautela": "Cautela (CV > 15%)",
        "imprecisa": f"Imprecisa ({CRITERIO_IMPRECISA[desfecho]})",
    }.get(nivel, str(nivel))


def alertas_precisao(df_prev, df_assoc, desfecho):
    """{"sem_ic", "imprecisa", "cautela"}: as estimativas exibidas que pedem aviso.

    A tabela de prevalência traz duas classificações: `precisao`, da prevalência, e
    `phq9_precisao`, da pontuação média. Vale a do desfecho escolhido.
    """
    alertas = {"sem_ic": [], "imprecisa": set(), "cautela": set()}
    if not df_prev.empty:
        for _, r in df_prev[df_prev["motivo_sem_ic"].fillna("").str.strip() != ""].iterrows():
            alertas["sem_ic"].append(
                f"{int(r['ano'])} — {r['grupo']} ({r['participacao']}: {r['motivo_sem_ic']})")
    coluna_prev = "precisao" if desfecho == "sintomas" else "phq9_precisao"
    for df, coluna in ((df_prev, coluna_prev), (df_assoc, "precisao")):
        for nivel in ("imprecisa", "cautela"):
            if not df.empty:
                alertas[nivel] |= {f"{int(r['ano'])} — {r['grupo']}"
                                   for _, r in df[df[coluna] == nivel].iterrows()}
    return {nome: sorted(itens) for nome, itens in alertas.items()}


def filtrar_testes(dados, anos, amostra, desfecho):
    """Testes conjuntos da amostra pedida. Vazio se não foram feitos: nunca troca a amostra."""
    testes = dados["analise_testes"]
    return testes[testes["ano"].isin(anos) & (testes["amostra"] == amostra)
                  & (testes["desfecho"] == desfecho)].copy()


def aviso_testes(testes, amostra):
    """O que falta nos testes conjuntos desta amostra; None no resultado principal."""
    if amostra == "principal":
        return None
    nome = ROTULOS_AMOSTRAS[amostra]
    if (testes["amostra"] == amostra).any():
        return (f"Para a amostra **{nome}**, só foi testada a interação com a idade, no "
                "agrupamento principal. Os outros testes existem apenas para o resultado principal.")
    return (f"**Não há testes conjuntos para a amostra {nome}.** Para vê-los, escolha "
            "\"Resultado principal\" no filtro de amostra.")


def filtrar_comparacoes(dados, amostra, desfecho):
    """Famílias de testes dos subgrupos, com os dois anos juntos."""
    comp = dados["analise_comparacoes"]
    return comp[(comp["amostra"] == amostra) & (comp["desfecho"] == desfecho)
                & (comp["nivel"] == "subgrupos")].copy()


def texto_comparacoes(comparacoes):
    """Explica o acaso esperado com o tamanho das famílias que estão na tabela exibida."""
    partes = []
    for testes, familia in comparacoes.groupby("testes", sort=False):
        nomes = dict.fromkeys(
            ROTULOS_AGRUPAMENTOS[a].split(":")[0] for a in familia["agrupamento"])
        partes.append(f"em {testes} testes ({', '.join(nomes)}), cerca de "
                      f"{numero(familia['esperados_ao_acaso'].iloc[0], 1)}")
    return ("Cada linha é uma família de testes, com 2013 e 2019 juntos. Se não houvesse diferença "
            f"alguma, alguns ficariam com p < 0,05 apenas por acaso: {'; '.join(partes)}. "
            "As colunas q < 0,05 aplicam a correção de Benjamini-Hochberg.")


def limites_rp(estimativas):
    """Limites e marcas do eixo log da RP: todo IC cabe inteiro, sem cortar pontas."""
    minimo = min(0.72, float(estimativas["ic_inf"].min()) * 0.88)
    maximo = max(1.38, float(estimativas["ic_sup"].max()) * 1.12)
    return minimo, maximo, [t for t in MARCAS_RP if minimo * 0.98 <= t <= maximo * 1.02]


def diagnosticar_disponibilidade(dados, anos, amostra, agrupamento, variavel, desfecho):
    """Explica de forma transparente por que uma combinação pode estar ausente.

    Nunca recalcula nada a partir de microdados: apenas consulta as tabelas publicadas
    da camada ouro para distinguir supressão por sigilo de combinações fora do plano.
    """
    avisos_sigilo = []
    avisos_plano = []

    if amostra != "principal" and agrupamento != "principal":
        avisos_plano.append(
            "As análises de sensibilidade foram calculadas apenas para o agrupamento principal "
            "(pelo menos uma vez por semana), conforme o plano em `config/analise.yaml`."
        )
        return avisos_sigilo, avisos_plano

    if amostra == "ajuste_fino":
        avisos_plano.append(
            "A sensibilidade de ajuste fino altera apenas o modelo ajustado "
            "(RP ajustada e diferença média ajustada); prevalências e medidas brutas não mudam "
            "e não são repetidas nesta amostra."
        )

    if agrupamento == "seis_categorias" and variavel not in ("total", "faixa_etaria"):
        avisos_plano.append(
            "No agrupamento com as seis respostas originais, as razões de prevalência e diferenças "
            "foram calculadas apenas para Total e Idade (nos demais grupos, as células ficam pequenas). "
            "As prevalências continuam disponíveis abaixo."
        )

    if amostra == "so_proprio":
        prev = dados["analise_prevalencia"]
        for ano in anos:
            existe_principal = not prev[
                (prev["ano"] == ano)
                & (prev["amostra"] == "principal")
                & (prev["agrupamento"] == agrupamento)
                & (prev["variavel"] == variavel)
            ].empty
            existe_proprio = not prev[
                (prev["ano"] == ano)
                & (prev["amostra"] == "so_proprio")
                & (prev["agrupamento"] == agrupamento)
                & (prev["variavel"] == variavel)
            ].empty
            if existe_principal and not existe_proprio:
                avisos_sigilo.append(
                    f"**PNS {ano} — {ROTULOS_VARIAVEIS[variavel]} (só própria pessoa):** "
                    "estimativas **suprimidas pela regra de sigilo** (`src/sigilo.py`). "
                    "Publicá-las permitiria isolar menos de 10 pessoas pela diferença em relação "
                    "à amostra principal."
                )

    return avisos_sigilo, avisos_plano


def filtrar_prevalencia(dados, anos, amostra, agrupamento, variavel, grupo_selecionado=None):
    """Filtra `ouro.analise_prevalencia` na ordem oficial de categorias."""
    prev = dados["analise_prevalencia"]
    cat = dados["categorias"]
    df = prev[
        prev["ano"].isin(anos)
        & (prev["amostra"] == amostra)
        & (prev["agrupamento"] == agrupamento)
        & (prev["variavel"] == variavel)
    ].copy()
    if grupo_selecionado and grupo_selecionado != "Todos os grupos":
        df = df[df["grupo"] == grupo_selecionado].copy()
    if df.empty:
        return df

    ordem_g = {g: i for i, g in enumerate(listar_grupos(cat, variavel))}
    mapa_col_part = {
        "principal": "participacao_principal",
        "alternativo": "participacao_alternativo",
        "alguma_vez": "participacao_alguma_vez",
        "seis_categorias": "freq_religiao",
    }
    col_part = mapa_col_part.get(agrupamento)
    ordem_p = {}
    if col_part:
        vals_p = cat[cat["variavel"] == col_part].sort_values("ordem")["valor"].tolist()
        ordem_p = {p: i for i, p in enumerate(vals_p)}

    df["_ord_g"] = df["grupo"].map(lambda g: ordem_g.get(g, 999))
    df["_ord_p"] = df["participacao"].map(lambda p: ordem_p.get(p, 999))
    df = df.sort_values(["ano", "_ord_g", "_ord_p"]).drop(columns=["_ord_g", "_ord_p"])
    return df.reset_index(drop=True)


def filtrar_associacao(dados, anos, amostra, agrupamento, variavel, desfecho, grupo_selecionado=None):
    """Filtra `ouro.analise_associacao` na ordem oficial de categorias."""
    assoc = dados["analise_associacao"]
    cat = dados["categorias"]
    df = assoc[
        assoc["ano"].isin(anos)
        & (assoc["amostra"] == amostra)
        & (assoc["agrupamento"] == agrupamento)
        & (assoc["variavel"] == variavel)
        & (assoc["desfecho"] == desfecho)
    ].copy()
    if grupo_selecionado and grupo_selecionado != "Todos os grupos":
        df = df[df["grupo"] == grupo_selecionado].copy()
    if df.empty:
        return df

    ordem_g = {g: i for i, g in enumerate(listar_grupos(cat, variavel))}
    ordem_m = {
        "rp_bruta": 0,
        "rp_ajustada": 1,
        "diferenca_pp": 2,
        "diferenca_media_bruta": 0,
        "diferenca_media_ajustada": 1,
    }
    df["_ord_g"] = df["grupo"].map(lambda g: ordem_g.get(g, 999))
    df["_ord_m"] = df["medida"].map(lambda m: ordem_m.get(m, 99))
    df = df.sort_values(["ano", "_ord_g", "categoria", "_ord_m"]).drop(
        columns=["_ord_g", "_ord_m"]
    )
    return df.reset_index(drop=True)


def tabela_prevalencia_formatada(df, desfecho="sintomas"):
    """Monta DataFrame legível em português, tratando valores suprimidos/ausentes."""
    if df.empty:
        return pd.DataFrame()
    linhas = []
    for _, r in df.iterrows():
        sem_ic = pd.notna(r["motivo_sem_ic"]) and str(r["motivo_sem_ic"]).strip() != ""
        if desfecho == "sintomas":
            valor_ic = com_ic(r["prevalencia_pct"], r["ic_inf"], r["ic_sup"], 1)
            prec = rotulo_precisao(r["precisao"], desfecho)
            nome_val = "Prevalência % (IC 95%)"
        else:
            valor_ic = com_ic(r["phq9_media"], r["phq9_ic_inf"], r["phq9_ic_sup"], 2)
            prec = rotulo_precisao(r["phq9_precisao"], desfecho)
            nome_val = "PHQ-9 médio (IC 95%)"
        if sem_ic:
            valor_ic += " (sem IC)"

        linhas.append({
            "Ano": int(r["ano"]),
            "Grupo": r["grupo"],
            "Participação": ROTULOS_PARTICIPACAO.get(r["participacao"], r["participacao"]),
            "n (arred. dezena)": formatar_contagem_sigilo(r["n"]),
            "Casos (arred. dezena)": formatar_contagem_sigilo(r["casos"]),
            "População aprox.": formatar_populacao(r["populacao"]),
            "% no grupo": numero(r["participacao_pct"], 1) if pd.notna(r["participacao_pct"]) else "–",
            nome_val: valor_ic,
            "Precisão": prec,
            "Observação": str(r["motivo_sem_ic"]) if sem_ic else "",
        })
    return pd.DataFrame(linhas)


def tabela_associacao_formatada(df):
    """Formata tabela de associações com IC 95%, p, q, n arredondado e precisão."""
    if df.empty:
        return pd.DataFrame()
    linhas = []
    for _, r in df.iterrows():
        eh_pp = r["medida"] == "diferenca_pp"
        casas = 1 if eh_pp else 2
        nao_est = pd.isna(r["estimativa"])
        est_txt = (
            "não estimável"
            if nao_est
            else com_ic(r["estimativa"], r["ic_inf"], r["ic_sup"], casas)
        )
        cat_txt = ROTULOS_PARTICIPACAO.get(r["categoria"], r["categoria"])
        ref_txt = ROTULOS_PARTICIPACAO.get(r["referencia"], r["referencia"])
        linhas.append({
            "Ano": int(r["ano"]),
            "Grupo": r["grupo"],
            "Comparação": f"{cat_txt} vs. {ref_txt}",
            "Medida": ROTULOS_MEDIDAS.get(r["medida"], r["medida"]),
            "Estimativa (IC 95%)": est_txt,
            "p": probabilidade(r["p_valor"]) if pd.notna(r["p_valor"]) else "–",
            "q (BH)": probabilidade(r["q_valor"]) if pd.notna(r["q_valor"]) else "–",
            "n (arred. dezena)": formatar_contagem_sigilo(r["n"]),
            "n no modelo": formatar_contagem_sigilo(r["n_modelo"]),
            "Precisão": rotulo_precisao(r["precisao"], r["desfecho"]),
        })
    return pd.DataFrame(linhas)


def grafico_interativo_associacao(df_assoc, anos, desfecho, variavel):
    """Gera figura Matplotlib honesta para o recorte filtrado no dashboard."""
    if df_assoc.empty:
        return None
    _aplicar_estilo_base()

    eh_rp = desfecho == "sintomas"
    med_bruta = "rp_bruta" if eh_rp else "diferenca_media_bruta"
    med_aj = "rp_ajustada" if eh_rp else "diferenca_media_ajustada"
    sub = df_assoc[df_assoc["medida"].isin([med_bruta, med_aj])].copy()
    if sub.empty:
        return None

    # Rótulo da linha: grupo (ou categoria vs ref quando seis_categorias)
    multi_cat = sub["categoria"].nunique() > 1
    sub["_chave"] = sub.apply(
        lambda r: (
            f"{ROTULOS_CURTOS_GRUPO.get(r['grupo'], r['grupo'])} — {r['categoria']}"
            if multi_cat and variavel != "total"
            else (r["categoria"] if multi_cat else ROTULOS_CURTOS_GRUPO.get(r["grupo"], r["grupo"]))
        ),
        axis=1,
    )
    chaves = list(dict.fromkeys(sub["_chave"].tolist()))
    anos_presentes = [a for a in anos if a in sub["ano"].unique()]
    if not anos_presentes:
        return None

    altura = max(3.6, 1.45 + 0.56 * len(chaves))
    largura = 12.2 if len(anos_presentes) == 2 else 8.2
    fig, axes = plt.subplots(
        1,
        len(anos_presentes),
        figsize=(largura, altura),
        sharey=True,
        gridspec_kw={"wspace": 0.16},
        squeeze=False,
    )
    axes = axes[0]
    y_pos = np.arange(len(chaves))[::-1]

    # Limites tirados dos dados: nenhum intervalo fica cortado.
    validos = sub[["estimativa", "ic_inf", "ic_sup"]].dropna()
    if validos.empty:
        plt.close(fig)
        return None

    if eh_rp:
        vmin, vmax, ticks = limites_rp(validos)
    else:
        lim = max(0.55, float(validos[["ic_inf", "ic_sup"]].abs().max().max()) * 1.15)

    for ax, ano in zip(axes, anos_presentes):
        _limpar_eixo(ax, grade_eixo="x")
        ax.set_title(f"PNS {ano}", pad=10, fontsize=10.5)
        if eh_rp:
            ax.set_xscale("log")
            ax.set_xlim(vmin, vmax)
            ax.xaxis.set_major_locator(FixedLocator(ticks))
            ax.xaxis.set_major_formatter(
                FixedFormatter([numero(t, 2 if (t * 10) % 1 else 1) for t in ticks])
            )
            ax.xaxis.set_minor_locator(FixedLocator([]))
            ax.axvline(1.0, color=COR_REF, linestyle="--", linewidth=1.1, zorder=1)
            ax.set_xlabel("Razão de prevalência (escala log; ref. = 1,0)")
        else:
            ax.set_xlim(-lim, lim)
            ax.axvline(0.0, color=COR_REF, linestyle="--", linewidth=1.1, zorder=1)
            ax.set_xlabel("Diferença de média no PHQ-9 (pontos; ref. = 0)")

        dados_ano = sub[sub["ano"] == ano]
        for i, chave in enumerate(chaves):
            y = y_pos[i]
            if i % 2 == 0:
                ax.axhspan(y - 0.46, y + 0.46, color=COR_FUNDO_FAIXA, zorder=0)
            linhas_c = dados_ano[dados_ano["_chave"] == chave]
            r_b = linhas_c[linhas_c["medida"] == med_bruta]
            r_a = linhas_c[linhas_c["medida"] == med_aj]
            tem_b = not r_b.empty
            tem_a = not r_a.empty
            if tem_b:
                rb = r_b.iloc[0]
                _desenhar_ponto_ic(
                    ax,
                    rb["estimativa"],
                    rb["ic_inf"],
                    rb["ic_sup"],
                    y + (0.15 if tem_a else 0.0),
                    cor=COR_LARANJA,
                    marcador="D",
                    preenchido=False,
                    tamanho=5.4,
                    imprecisa=rb["precisao"] == "imprecisa",
                )
            if tem_a:
                ra = r_a.iloc[0]
                _desenhar_ponto_ic(
                    ax,
                    ra["estimativa"],
                    ra["ic_inf"],
                    ra["ic_sup"],
                    y - (0.15 if tem_b else 0.0),
                    cor=COR_AZUL,
                    marcador="o",
                    preenchido=True,
                    tamanho=6.3,
                    imprecisa=ra["precisao"] == "imprecisa",
                )

        ax.set_ylim(-0.65, len(chaves) - 0.35)

    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(chaves, fontsize=8.8)
    for ax in axes:
        ax.tick_params(axis="y", length=0)

    handles = [
        Line2D([0], [0], color=COR_AZUL, marker="o", markersize=6.2, linewidth=1.8,
               label="Ajustada (IC 95%)"),
        Line2D([0], [0], color=COR_LARANJA, marker="D", markerfacecolor="#FFFFFF",
               markeredgewidth=1.4, markersize=5.4, linewidth=1.6, label="Bruta (IC 95%)"),
        Line2D([0], [0], color=COR_AZUL, marker="o", markerfacecolor="#FFFFFF",
               linestyle=":", markersize=5.5, linewidth=1.4, alpha=0.65, label="Imprecisa"),
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.55, 0.99),
        ncol=3,
        frameon=False,
        fontsize=8.5,
    )
    fig.text(
        0.02,
        0.01,
        f"Fonte: {FONTE_PADRAO}. Associação transversal, não indica causalidade.",
        fontsize=7.8,
        color=COR_SUBTEXTO,
    )
    fig.subplots_adjust(left=0.28, right=0.97, top=0.84, bottom=0.18)
    return fig


def grafico_interativo_prevalencia(df_prev, anos, desfecho):
    """Gera gráfico de prevalência (%) ou PHQ-9 médio com eixo iniciado em zero."""
    if df_prev.empty:
        return None
    _aplicar_estilo_base()

    anos_presentes = [a for a in anos if a in df_prev["ano"].unique()]
    if not anos_presentes:
        return None

    eh_prev = desfecho == "sintomas"
    col_v = "prevalencia_pct" if eh_prev else "phq9_media"
    col_lo = "ic_inf" if eh_prev else "phq9_ic_inf"
    col_hi = "ic_sup" if eh_prev else "phq9_ic_sup"
    col_prec = "precisao" if eh_prev else "phq9_precisao"

    grupos = list(dict.fromkeys(df_prev["grupo"].tolist()))
    parts = list(dict.fromkeys(df_prev["participacao"].tolist()))

    # Para muitas categorias (ex.: 6 respostas × vários grupos), limita a barras limpas por grupo
    paleta = [COR_AZUL, COR_AMBAR, "#009E73", COR_LARANJA, "#CC79A7", COR_CINZA]
    largura_total = 0.78
    largura_barra = largura_total / max(1, len(parts))

    ymax = float(df_prev[col_hi].dropna().max()) if not df_prev[col_hi].dropna().empty else 15.0
    ymax = max(ymax * 1.18, 12.0 if eh_prev else 5.0)

    fig, axes = plt.subplots(
        1,
        len(anos_presentes),
        figsize=(12.2 if len(anos_presentes) == 2 else 8.2, 4.8),
        sharey=True,
        gridspec_kw={"wspace": 0.10},
        squeeze=False,
    )
    axes = axes[0]
    x = np.arange(len(grupos))

    for idx_ano, (ax, ano) in enumerate(zip(axes, anos_presentes)):
        _limpar_eixo(ax, grade_eixo="y")
        ax.set_title(f"PNS {ano}", pad=10, fontsize=10.5)
        sub_ano = df_prev[df_prev["ano"] == ano]

        for j, part in enumerate(parts):
            offset = (j - (len(parts) - 1) / 2) * largura_barra
            cor = paleta[j % len(paleta)]
            rotulo = ROTULOS_PARTICIPACAO.get(part, part)

            vals, err_lo, err_hi, sem_ic_flags, imp_flags = [], [], [], [], []
            for g in grupos:
                lin = sub_ano[(sub_ano["grupo"] == g) & (sub_ano["participacao"] == part)]
                if lin.empty or pd.isna(lin.iloc[0][col_v]):
                    vals.append(0.0)
                    err_lo.append(0.0)
                    err_hi.append(0.0)
                    sem_ic_flags.append(True)
                    imp_flags.append(True)
                else:
                    r = lin.iloc[0]
                    v = float(r[col_v])
                    lo = r[col_lo]
                    hi = r[col_hi]
                    vals.append(v)
                    if pd.isna(lo) or pd.isna(hi):
                        err_lo.append(0.0)
                        err_hi.append(0.0)
                        sem_ic_flags.append(True)
                    else:
                        err_lo.append(max(0.0, v - float(lo)))
                        err_hi.append(max(0.0, float(hi) - v))
                        sem_ic_flags.append(False)
                    imp_flags.append(r[col_prec] == "imprecisa")

            for i, (v, elo, ehi, s_ic, imp) in enumerate(
                zip(vals, err_lo, err_hi, sem_ic_flags, imp_flags)
            ):
                ax.bar(
                    x[i] + offset,
                    v,
                    width=largura_barra * 0.92,
                    color=cor,
                    alpha=0.45 if imp else 0.95,
                    edgecolor=cor if imp else "#FFFFFF",
                    hatch="///" if imp else None,
                    linewidth=0.8,
                    label=rotulo if (idx_ano == 0 and i == 0) else None,
                    zorder=3,
                )
                if not s_ic and v > 0:
                    ax.errorbar(
                        x[i] + offset,
                        v,
                        yerr=[[elo], [ehi]],
                        fmt="none",
                        ecolor=COR_TEXTO,
                        elinewidth=1.1,
                        capsize=2.6,
                        zorder=4,
                    )

        rotulos_x = [ROTULOS_CURTOS_GRUPO.get(g, g) for g in grupos]
        ax.set_xticks(x)
        rotacao = 25 if len(grupos) > 4 else 0
        ha = "right" if rotacao else "center"
        ax.set_xticklabels(rotulos_x, fontsize=8.3, rotation=rotacao, ha=ha)
        ax.set_ylim(0, ymax)

    axes[0].set_ylabel(
        "Prevalência (%) — PHQ-9 ≥ 10" if eh_prev else "Pontuação média no PHQ-9 (0 a 27)"
    )
    handles, labels = axes[0].get_legend_handles_labels()
    if handles:
        fig.legend(
            handles,
            labels,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.985),
            ncol=min(3, len(handles)),
            frameon=False,
            fontsize=8.3,
        )
    fig.text(
        0.02,
        0.01,
        f"Barras hachuradas = estimativa imprecisa. Fonte: {FONTE_PADRAO}.",
        fontsize=7.8,
        color=COR_SUBTEXTO,
    )
    fig.subplots_adjust(left=0.08, right=0.98, top=0.81, bottom=0.25 if len(grupos) > 4 else 0.17)
    return fig
