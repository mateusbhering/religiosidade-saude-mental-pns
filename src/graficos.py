"""Gera os gráficos PNG da etapa 6 exclusivamente a partir da camada ouro.

Uso: .venv/bin/python -m src.graficos

Lê apenas as tabelas ouro via `ler_sem_spark` (sem Spark nem Java), usa Matplotlib
em modo não interativo (`Agg`) e grava o cache do Matplotlib dentro da pasta do
projeto (`.cache/matplotlib`).
"""

import os
import sys
from pathlib import Path

from src.config import RAIZ, carregar_config
from src.resumo import com_ic, numero, p_com_sinal
from src.tabelas import ler_sem_spark

# Configura o Matplotlib antes de importar pyplot: sem janela e cache dentro do projeto.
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

FONTE_PADRAO = "IBGE, Pesquisa Nacional de Saúde 2013/2019; elaboração própria"

# Paleta acessível (inspirada em Okabe-Ito) com redundância de cor e forma.
COR_AZUL = "#0072B2"
COR_LARANJA = "#D55E00"
COR_AMBAR = "#E69F00"
COR_VERDE = "#009E73"
COR_TEXTO = "#1E293B"
COR_SUBTEXTO = "#475569"
COR_CINZA = "#64748B"
COR_GRADE = "#E2E8F0"
COR_FUNDO_FAIXA = "#F8FAFC"
COR_REF = "#334155"

ROTULOS_VARIAVEIS = {
    "total": "Total",
    "faixa_etaria": "Idade",
    "sexo": "Sexo",
    "faixa_renda": "Renda per capita",
    "escolaridade_grupo": "Escolaridade",
    "cor_raca": "Cor ou raça",
    "regiao": "Região",
}

ROTULOS_CURTOS_GRUPO = {
    "Todos": "Todos os adultos (≥ 18 anos)",
    "Até ¼ salário mínimo": "Até ¼ SM",
    "Mais de ¼ até ½ salário mínimo": "> ¼ até ½ SM",
    "Mais de ½ até 1 salário mínimo": "> ½ até 1 SM",
    "Mais de 1 até 2 salários mínimos": "> 1 até 2 SM",
    "Mais de 2 até 3 salários mínimos": "> 2 até 3 SM",
    "Mais de 3 até 5 salários mínimos": "> 3 até 5 SM",
    "Mais de 5 salários mínimos": "> 5 SM",
    "Sem instrução e fundamental incompleto": "Sem instr. / Fund. incomp.",
    "Fundamental completo e médio incompleto": "Fund. comp. / Médio incomp.",
    "Médio completo e superior incompleto": "Médio comp. / Sup. incomp.",
    "Superior completo": "Superior completo",
}

ROTULOS_CURTOS_FREQ = {
    "Nenhuma vez": "Nenhuma\nvez",
    "Uma vez no ano": "1x no\nano",
    "Algumas vezes no ano": "Algumas\nvezes/ano",
    "De 2 a 3 vezes por mês": "2 a 3x\npor mês",
    "Uma vez por semana": "1x por\nsemana",
    "Mais de uma vez por semana": "> 1x por\nsemana",
}

ARQUIVOS_GRAFICOS = (
    "01_panorama_principal.png",
    "02_prevalencia_por_idade.png",
    "03_subgrupos_rp.png",
    "04_seis_frequencias.png",
    "05_cortes_e_sensibilidade.png",
    "06_comparacao_literatura.png",
)


def _aplicar_estilo_base():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "text.color": COR_TEXTO,
        "axes.labelcolor": COR_TEXTO,
        "xtick.color": COR_SUBTEXTO,
        "ytick.color": COR_TEXTO,
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "savefig.facecolor": "#FFFFFF",
    })


def carregar_dados_ouro(config):
    """Lê exclusivamente as tabelas publicadas da camada ouro, sem Spark."""
    nomes = (
        "analise_prevalencia",
        "analise_associacao",
        "analise_testes",
        "analise_comparacoes",
        "analise_sensibilidade",
        "analise_literatura",
        "categorias",
    )
    return {nome: ler_sem_spark(config, "ouro", nome) for nome in nomes}


def _ordem_categorias(categorias_df, variavel):
    sub = categorias_df[categorias_df["variavel"] == variavel].sort_values("ordem")
    return sub["valor"].tolist()


def _limpar_eixo(ax, grade_eixo="x"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grade_eixo, color=COR_GRADE, linestyle="-", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)


def _configurar_eixo_log_rp(ax, xmin, xmax, ticks):
    ax.set_xscale("log")
    ax.set_xlim(xmin, xmax)
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_major_formatter(
        FixedFormatter([numero(t, 2 if (t * 10) % 1 else 1) for t in ticks])
    )
    ax.xaxis.set_minor_locator(FixedLocator([]))
    ax.axvline(1.0, color=COR_REF, linestyle="--", linewidth=1.1, zorder=1)


def _adicionar_rodape(fig, nota, y=0.012):
    texto = f"{nota}\nFonte: {FONTE_PADRAO}."
    fig.text(
        0.02,
        y,
        texto,
        ha="left",
        va="bottom",
        fontsize=8,
        color=COR_SUBTEXTO,
        linespacing=1.35,
    )


def _formatar_ic_rp(row):
    if row is None or pd.isna(row["estimativa"]):
        return "não estimável"
    estrela = "*" if (pd.notna(row["q_valor"]) and row["q_valor"] < 0.05) else ""
    return (
        f"{numero(row['estimativa'], 2)} "
        f"({numero(row['ic_inf'], 2)}–{numero(row['ic_sup'], 2)}){estrela}"
    )


def _buscar_linha(df, **filtros):
    mask = pd.Series(True, index=df.index)
    for col, val in filtros.items():
        mask &= df[col] == val
    achadas = df[mask]
    if achadas.empty:
        return None
    return achadas.iloc[0]


def _desenhar_ponto_ic(
    ax,
    x,
    ic_inf,
    ic_sup,
    y,
    cor,
    marcador="o",
    preenchido=True,
    tamanho=6.5,
    imprecisa=False,
    zorder=3,
):
    if pd.isna(x) or pd.isna(ic_inf) or pd.isna(ic_sup):
        return
    estilo_linha = ":" if imprecisa else "-"
    alfa = 0.65 if imprecisa else 1.0
    lw = 1.4 if imprecisa else 1.8
    ax.plot([ic_inf, ic_sup], [y, y], color=cor, linestyle=estilo_linha, linewidth=lw,
            alpha=alfa, zorder=zorder)
    ax.plot([ic_inf, ic_inf], [y - 0.08, y + 0.08], color=cor, linewidth=1.0,
            alpha=alfa, zorder=zorder)
    ax.plot([ic_sup, ic_sup], [y - 0.08, y + 0.08], color=cor, linewidth=1.0,
            alpha=alfa, zorder=zorder)
    ax.plot(
        x,
        y,
        marker=marcador,
        markersize=tamanho,
        markerfacecolor=cor if (preenchido and not imprecisa) else "#FFFFFF",
        markeredgecolor=cor,
        markeredgewidth=1.5,
        alpha=alfa,
        zorder=zorder + 1,
    )


def _teste_interacao_texto(testes, ano, modelo, escala, variavel="faixa_etaria",
                           agrupamento="principal"):
    """O p da interação na mesma medida que o gráfico mostra: quem chama escolhe qual."""
    linha = _buscar_linha(
        testes,
        ano=ano,
        amostra="principal",
        agrupamento=agrupamento,
        desfecho="sintomas",
        tipo="interacao",
        variavel=variavel,
        modelo=modelo,
        escala=escala,
    )
    return "" if linha is None else p_com_sinal(linha["p_valor"])


# ---------------------------------------------------------------------------
# Gráfico 1: Panorama principal (gráfico de destaque do README)
# ---------------------------------------------------------------------------


def grafico_01_panorama_principal(dados, destino):
    """Gráfico principal: Total, todas as faixas etárias e demais subgrupos com q < 0,05."""
    _aplicar_estilo_base()
    assoc = dados["analise_associacao"]
    testes = dados["analise_testes"]
    cat = dados["categorias"]

    base = assoc[
        (assoc["amostra"] == "principal")
        & (assoc["agrupamento"] == "principal")
        & (assoc["desfecho"] == "sintomas")
        & (assoc["medida"].isin(["rp_bruta", "rp_ajustada"]))
    ]

    # Critério objetivo e pré-especificado para os destaques fora de faixa etária:
    # qualquer subgrupo (exceto faixa_etaria) com q < 0,05 na RP bruta ou ajustada
    # em 2013 ou 2019 (inclui tanto menos quanto mais sintomas entre frequentes).
    q_sig = base[
        (base["variavel"].isin(["sexo", "faixa_renda", "escolaridade_grupo", "cor_raca", "regiao"]))
        & (base["q_valor"].notna())
        & (base["q_valor"] < 0.05)
    ][["variavel", "grupo"]].drop_duplicates()

    # Ordena de forma transparente: primeiro os que tiveram RP > 1 (mais sintomas),
    # depois os com RP < 1 (menos sintomas), seguindo a ordem das variáveis.
    destaques = []
    for _, r in q_sig.iterrows():
        sub = base[(base["variavel"] == r["variavel"]) & (base["grupo"] == r["grupo"])]
        sig_rows = sub[sub["q_valor"] < 0.05]
        direcao = 0 if (sig_rows["estimativa"] > 1).any() else 1
        ordem_var = list(ROTULOS_VARIAVEIS).index(r["variavel"])
        ordem_grp = _ordem_categorias(cat, r["variavel"]).index(r["grupo"])
        destaques.append((direcao, ordem_var, ordem_grp, r["variavel"], r["grupo"]))
    destaques.sort()

    faixas_idade = [f for f in _ordem_categorias(cat, "faixa_etaria") if f != "15 a 17 anos"]

    linhas = [
        ("secao", "Total"),
        ("item", "total", "Todos", "Todos os adultos (≥ 18 anos)"),
        ("secao", "Por faixa etária (pergunta central)"),
        *(("item", "faixa_etaria", f, f) for f in faixas_idade),
        ("secao", "Outros grupos com q < 0,05"),
        *(
            ("item", v, g, f"{ROTULOS_VARIAVEIS[v]}: {ROTULOS_CURTOS_GRUPO.get(g, g)}")
            for _, _, _, v, g in destaques
        ),
    ]

    n_linhas = len(linhas)
    fig, axes = plt.subplots(
        1, 2, figsize=(13.8, 7.6), sharey=True, gridspec_kw={"wspace": 0.42}
    )

    y_pos = np.arange(n_linhas)[::-1]
    anos = [2013, 2019]

    for idx, (ax, ano) in enumerate(zip(axes, anos)):
        _limpar_eixo(ax, grade_eixo="x")
        _configurar_eixo_log_rp(ax, 0.52, 2.05, [0.55, 0.7, 0.85, 1.0, 1.25, 1.5, 1.9])
        p_int = _teste_interacao_texto(testes, ano, "ajustado", "razao")
        ax.set_title(f"PNS {ano}  (RP ajustada × idade: {p_int})", pad=22, fontsize=10.8)

        # Cabeçalho da coluna numérica à direita do painel
        ax.text(
            1.02,
            1.015,
            "RP ajustada (IC 95%)",
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=8.3,
            fontweight="bold",
            color=COR_SUBTEXTO,
        )

        # Orientação de leitura acima do eixo X
        ax.text(
            0.01,
            1.015,
            "← Menos sintomas",
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=7.8,
            color=COR_AZUL,
        )
        ax.text(
            0.99,
            1.015,
            "Mais sintomas →",
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=7.8,
            color=COR_LARANJA,
        )

        item_idx = 0
        for row_idx, item in enumerate(linhas):
            y = y_pos[row_idx]
            if item[0] == "secao":
                if idx == 0:
                    ax.text(
                        -0.02,
                        y,
                        item[1],
                        transform=ax.get_yaxis_transform(),
                        ha="right",
                        va="center",
                        fontsize=9.2,
                        fontweight="bold",
                        color=COR_TEXTO,
                    )
                ax.axhline(y - 0.42, color="#E2E8F0", linewidth=0.8, zorder=0)
                continue

            _, var, grp, _ = item
            if item_idx % 2 == 0:
                ax.axhspan(y - 0.48, y + 0.48, color=COR_FUNDO_FAIXA, zorder=0)
            item_idx += 1

            r_bruta = _buscar_linha(
                base, ano=ano, variavel=var, grupo=grp, medida="rp_bruta"
            )
            r_aj = _buscar_linha(
                base, ano=ano, variavel=var, grupo=grp, medida="rp_ajustada"
            )

            # Deslocamento vertical sutil para não sobrepor bruta e ajustada
            if r_bruta is not None:
                _desenhar_ponto_ic(
                    ax,
                    r_bruta["estimativa"],
                    r_bruta["ic_inf"],
                    r_bruta["ic_sup"],
                    y + 0.16,
                    cor=COR_LARANJA,
                    marcador="D",
                    preenchido=False,
                    tamanho=5.2,
                    imprecisa=r_bruta["precisao"] == "imprecisa",
                )
            if r_aj is not None:
                _desenhar_ponto_ic(
                    ax,
                    r_aj["estimativa"],
                    r_aj["ic_inf"],
                    r_aj["ic_sup"],
                    y - 0.16,
                    cor=COR_AZUL,
                    marcador="o",
                    preenchido=True,
                    tamanho=6.3,
                    imprecisa=r_aj["precisao"] == "imprecisa",
                )
                destaque_q = pd.notna(r_aj["q_valor"]) and r_aj["q_valor"] < 0.05
                ax.text(
                    1.02,
                    y,
                    _formatar_ic_rp(r_aj),
                    transform=ax.get_yaxis_transform(),
                    ha="left",
                    va="center",
                    fontsize=8.2,
                    fontweight="bold" if destaque_q else "normal",
                    color=COR_TEXTO if destaque_q else COR_SUBTEXTO,
                )

        ax.set_xlabel("Razão de prevalência (escala log; referência = 1,0)", labelpad=6)
        ax.set_ylim(-0.7, n_linhas - 0.3)

    # Rótulos do eixo Y só nos itens (seções foram escritas em negrito acima)
    yticks = [y_pos[i] for i, it in enumerate(linhas) if it[0] == "item"]
    ylabels = [it[3] for it in linhas if it[0] == "item"]
    axes[0].set_yticks(yticks)
    axes[0].set_yticklabels(ylabels, fontsize=9)
    axes[0].tick_params(axis="y", length=0)
    axes[1].tick_params(axis="y", length=0)

    # Legenda no topo em linha única, sem tocar nos títulos dos painéis
    handles = [
        Line2D([0], [0], color=COR_AZUL, marker="o", markersize=6.5, linewidth=1.8,
               label="RP ajustada (sociodemográficas)"),
        Line2D([0], [0], color=COR_LARANJA, marker="D", markerfacecolor="#FFFFFF",
               markeredgewidth=1.5, markersize=5.5, linewidth=1.8,
               label="RP bruta"),
        Line2D([0], [0], color=COR_REF, linestyle="--", linewidth=1.1,
               label="RP = 1,0 (referência)"),
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.54, 0.895),
        ncol=3,
        frameon=False,
        fontsize=8.7,
        columnspacing=2.0,
    )

    fig.suptitle(
        "Participação religiosa semanal e sintomas depressivos (PHQ-9 ≥ 10) no Brasil",
        x=0.02,
        y=0.975,
        ha="left",
        fontsize=13.2,
        fontweight="bold",
    )
    fig.text(
        0.02,
        0.926,
        "Razão de prevalência (frequente ≥ 1x/sem. vs. infrequente) com IC 95%. "
        "Na maioria, sem evidência estatística de diferença; menor prevalência em 60+; mais sintomas na bruta em Norte 2013 e até ¼ SM 2019.",
        ha="left",
        fontsize=8.6,
        color=COR_SUBTEXTO,
    )

    _adicionar_rodape(
        fig,
        "* q < 0,05 na RP ajustada (Benjamini-Hochberg, 54 testes). "
        "Critério dos outros grupos: todos os subgrupos fora de idade com q < 0,05 na RP bruta ou ajustada.\n"
        "No título, p do teste conjunto de que a RP ajustada é igual nas quatro faixas etárias. "
        "Dados transversais: associação, não causalidade. A PNS não informa a religião; anos analisados em separado.",
        y=0.010,
    )

    fig.subplots_adjust(left=0.255, right=0.885, top=0.785, bottom=0.155)
    fig.savefig(destino, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Gráfico 2: Prevalência (%) por faixa etária e frequência (eixo a partir de 0%)
# ---------------------------------------------------------------------------


def grafico_02_prevalencia_por_idade(dados, destino):
    """Prevalência (%) de sintomas depressivos por faixa etária (eixo a partir de 0%)."""
    _aplicar_estilo_base()
    prev = dados["analise_prevalencia"]
    testes = dados["analise_testes"]
    cat = dados["categorias"]

    base = prev[
        (prev["amostra"] == "principal")
        & (prev["agrupamento"] == "principal")
        & (prev["variavel"].isin(["total", "faixa_etaria"]))
    ]
    faixas = [f for f in _ordem_categorias(cat, "faixa_etaria") if f != "15 a 17 anos"]
    itens = [("total", "Todos", "Todos\n(≥ 18 anos)"), *(
        (
            "faixa_etaria",
            f,
            "60 anos\nou mais" if f == "60 anos ou mais" else f.replace(" anos", "\nanos"),
        )
        for f in faixas
    )]

    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.8), sharey=True, gridspec_kw={"wspace": 0.08})
    x = np.arange(len(itens))
    largura = 0.36

    for ax, ano in zip(axes, [2013, 2019]):
        _limpar_eixo(ax, grade_eixo="y")
        p_int = _teste_interacao_texto(testes, ano, "bruto", "diferenca")
        ax.set_title(f"PNS {ano}  (diferença bruta × idade: {p_int})", pad=10, fontsize=10.8)

        for offset, part, cor, rotulo in [
            (-largura / 2, "frequente", COR_AZUL, "Frequente (≥ 1x/semana)"),
            (largura / 2, "infrequente", COR_AMBAR, "Infrequente (≤ 2–3x/mês ou nunca)"),
        ]:
            vals, err_inf, err_sup = [], [], []
            for var, grp, _ in itens:
                r = _buscar_linha(base, ano=ano, variavel=var, grupo=grp, participacao=part)
                v = float(r["prevalencia_pct"])
                vals.append(v)
                err_inf.append(max(0.0, v - float(r["ic_inf"])))
                err_sup.append(max(0.0, float(r["ic_sup"]) - v))

            barras = ax.bar(
                x + offset,
                vals,
                width=largura,
                color=cor,
                edgecolor="#FFFFFF",
                linewidth=0.8,
                label=rotulo if ano == 2013 else None,
                zorder=3,
            )
            ax.errorbar(
                x + offset,
                vals,
                yerr=[err_inf, err_sup],
                fmt="none",
                ecolor=COR_TEXTO,
                elinewidth=1.2,
                capsize=3.2,
                capthick=1.1,
                zorder=4,
            )
            for bx, v, es in zip(barras, vals, err_sup):
                ax.text(
                    bx.get_x() + bx.get_width() / 2,
                    v + es + 0.35,
                    f"{numero(v, 1)}%",
                    ha="center",
                    va="bottom",
                    fontsize=8.2,
                    color=COR_TEXTO,
                )

        ax.set_xticks(x)
        ax.set_xticklabels([it[2] for it in itens], fontsize=8.8)
        ax.set_ylim(0, 16.5)
        ax.set_yticks(range(0, 17, 2))
        ax.set_yticklabels([f"{v}%" for v in range(0, 17, 2)])
        # Linha sutil separando Total das faixas etárias
        ax.axvline(0.5, color="#CBD5E1", linestyle=":", linewidth=1.0, zorder=1)

    axes[0].set_ylabel("Prevalência de sintomas depressivos (PHQ-9 ≥ 10)")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.895),
        ncol=2,
        frameon=False,
        fontsize=9.2,
    )

    fig.suptitle(
        "Prevalência de sintomas depressivos por faixa etária e frequência religiosa",
        x=0.02,
        y=0.97,
        ha="left",
        fontsize=12.8,
        fontweight="bold",
    )
    idosos = _buscar_linha(
        dados["analise_associacao"], ano=2019, amostra="principal", agrupamento="principal",
        variavel="faixa_etaria", grupo="60 anos ou mais", medida="diferenca_pp")
    fig.text(
        0.02,
        0.918,
        "Prevalência ponderada (%) com IC 95% e eixo iniciado em zero. Nos idosos, em 2019, a diferença é de "
        f"{com_ic(idosos['estimativa'], idosos['ic_inf'], idosos['ic_sup'], 1)} p.p.; "
        f"com a correção por comparações múltiplas, {p_com_sinal(idosos['q_valor'], 'q')}.",
        ha="left",
        fontsize=8.8,
        color=COR_SUBTEXTO,
    )
    _adicionar_rodape(
        fig,
        "Estimativas brutas ponderadas (adultos ≥ 18 anos). No título, p do teste conjunto de que a diferença bruta, em p.p., é igual nas quatro faixas.\n"
        "PHQ-9 ≥ 10 é rastreio, não diagnóstico. 2013 e 2019 têm redação ligeiramente diferente e não medem tendência.",
        y=0.015,
    )

    fig.subplots_adjust(left=0.075, right=0.98, top=0.78, bottom=0.185)
    fig.savefig(destino, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Gráfico 3: Painel completo de todos os 27 subgrupos (RP ajustada e bruta)
# ---------------------------------------------------------------------------


def grafico_03_subgrupos_rp(dados, destino):
    """Forest plot completo dos 27 subgrupos sociodemográficos nos dois anos."""
    _aplicar_estilo_base()
    assoc = dados["analise_associacao"]
    comp = dados["analise_comparacoes"]
    cat = dados["categorias"]

    base = assoc[
        (assoc["amostra"] == "principal")
        & (assoc["agrupamento"] == "principal")
        & (assoc["desfecho"] == "sintomas")
        & (assoc["medida"].isin(["rp_bruta", "rp_ajustada"]))
    ]

    variaveis = ["faixa_etaria", "sexo", "faixa_renda", "escolaridade_grupo", "cor_raca", "regiao"]
    linhas = []
    for var in variaveis:
        linhas.append(("secao", ROTULOS_VARIAVEIS[var]))
        grupos = [g for g in _ordem_categorias(cat, var) if g != "15 a 17 anos"]
        for grp in grupos:
            rotulo = ROTULOS_CURTOS_GRUPO.get(grp, grp)
            linhas.append(("item", var, grp, rotulo))

    # Confere quantos tiveram q < 0,05 na família principal (54 testes)
    comp_aj = _buscar_linha(
        comp,
        amostra="principal",
        agrupamento="principal",
        desfecho="sintomas",
        medida="rp_ajustada",
        nivel="subgrupos",
    )
    n_testes = int(comp_aj["testes"]) if comp_aj is not None else 54
    n_q_menos = int(comp_aj["q_menor_005_a_menos"]) if comp_aj is not None else 0
    n_q_mais = int(comp_aj["q_menor_005_a_mais"]) if comp_aj is not None else 0

    n_linhas = len(linhas)
    fig, axes = plt.subplots(
        1, 2, figsize=(14.2, 13.4), sharey=True, gridspec_kw={"wspace": 0.42}
    )
    y_pos = np.arange(n_linhas)[::-1]

    for idx, (ax, ano) in enumerate(zip(axes, [2013, 2019])):
        _limpar_eixo(ax, grade_eixo="x")
        _configurar_eixo_log_rp(ax, 0.18, 3.1, [0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0])
        ax.set_title(f"PNS {ano}", pad=20, fontsize=11)

        ax.text(
            1.02,
            1.01,
            "RP ajustada (IC 95%)",
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color=COR_SUBTEXTO,
        )
        ax.text(
            0.01,
            1.01,
            "← Menos sintomas",
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=7.8,
            color=COR_AZUL,
        )
        ax.text(
            0.99,
            1.01,
            "Mais sintomas →",
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=7.8,
            color=COR_LARANJA,
        )

        item_idx = 0
        for row_idx, item in enumerate(linhas):
            y = y_pos[row_idx]
            if item[0] == "secao":
                if idx == 0:
                    ax.text(
                        -0.02,
                        y,
                        item[1],
                        transform=ax.get_yaxis_transform(),
                        ha="right",
                        va="center",
                        fontsize=9.3,
                        fontweight="bold",
                        color=COR_TEXTO,
                    )
                ax.axhline(y - 0.44, color="#CBD5E1", linewidth=0.8, zorder=0)
                continue

            _, var, grp, _ = item
            if item_idx % 2 == 0:
                ax.axhspan(y - 0.48, y + 0.48, color=COR_FUNDO_FAIXA, zorder=0)
            item_idx += 1

            r_bruta = _buscar_linha(base, ano=ano, variavel=var, grupo=grp, medida="rp_bruta")
            r_aj = _buscar_linha(base, ano=ano, variavel=var, grupo=grp, medida="rp_ajustada")

            if r_bruta is not None:
                _desenhar_ponto_ic(
                    ax,
                    r_bruta["estimativa"],
                    r_bruta["ic_inf"],
                    r_bruta["ic_sup"],
                    y + 0.17,
                    cor=COR_LARANJA,
                    marcador="D",
                    preenchido=False,
                    tamanho=4.6,
                    imprecisa=r_bruta["precisao"] == "imprecisa",
                )
            if r_aj is not None:
                prec = r_aj["precisao"]
                _desenhar_ponto_ic(
                    ax,
                    r_aj["estimativa"],
                    r_aj["ic_inf"],
                    r_aj["ic_sup"],
                    y - 0.17,
                    cor=COR_AZUL,
                    marcador="o",
                    preenchido=True,
                    tamanho=5.6,
                    imprecisa=prec == "imprecisa",
                )
                sufixo_prec = ""
                if prec == "imprecisa":
                    sufixo_prec = " [imp.]"
                elif prec == "cautela":
                    sufixo_prec = " [caut.]"
                destaque_q = pd.notna(r_aj["q_valor"]) and r_aj["q_valor"] < 0.05
                ax.text(
                    1.02,
                    y,
                    _formatar_ic_rp(r_aj) + sufixo_prec,
                    transform=ax.get_yaxis_transform(),
                    ha="left",
                    va="center",
                    fontsize=7.9,
                    fontweight="bold" if destaque_q else "normal",
                    color=COR_CINZA if prec == "imprecisa" else (COR_TEXTO if destaque_q else COR_SUBTEXTO),
                )

        ax.set_xlabel("Razão de prevalência (escala log; referência = 1,0)", labelpad=6)
        ax.set_ylim(-0.7, n_linhas - 0.3)

    yticks = [y_pos[i] for i, it in enumerate(linhas) if it[0] == "item"]
    ylabels = [it[3] for it in linhas if it[0] == "item"]
    axes[0].set_yticks(yticks)
    axes[0].set_yticklabels(ylabels, fontsize=8.7)
    axes[0].tick_params(axis="y", length=0)
    axes[1].tick_params(axis="y", length=0)

    handles = [
        Line2D([0], [0], color=COR_AZUL, marker="o", markersize=6, linewidth=1.8,
               label="RP ajustada (precisão boa/cautela)"),
        Line2D([0], [0], color=COR_LARANJA, marker="D", markerfacecolor="#FFFFFF",
               markeredgewidth=1.4, markersize=5, linewidth=1.6, label="RP bruta"),
        Line2D([0], [0], color=COR_AZUL, marker="o", markerfacecolor="#FFFFFF",
               linestyle=":", markersize=5.5, linewidth=1.4, alpha=0.65,
               label="Estimativa imprecisa (< 30 casos ou CV > 30%)"),
        Line2D([0], [0], color=COR_REF, linestyle="--", linewidth=1.1, label="RP = 1,0"),
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.54, 0.942),
        ncol=2,
        frameon=False,
        fontsize=8.6,
    )

    fig.suptitle(
        "Todos os 27 subgrupos sociodemográficos: RP bruta e ajustada (2013 e 2019)",
        x=0.02,
        y=0.982,
        ha="left",
        fontsize=13.0,
        fontweight="bold",
    )
    fig.text(
        0.02,
        0.958,
        f"Na família principal ({n_testes} testes de RP ajustada nos dois anos), na maioria não há evidência estatística de diferença; "
        f"apenas {n_q_menos + n_q_mais} resistem à correção por comparações múltiplas (q < 0,05: {n_q_menos} a menos, {n_q_mais} a mais).",
        ha="left",
        fontsize=8.8,
        color=COR_SUBTEXTO,
    )
    _adicionar_rodape(
        fig,
        "* q < 0,05 na RP ajustada (Benjamini-Hochberg). [caut.] = CV > 15%; [imp.] = menos de 30 casos na amostra ou CV > 30%. "
        "Frequente (≥ 1x/sem.) vs. infrequente. Associação transversal, não causalidade; a PNS não informa a religião.",
        y=0.008,
    )

    fig.subplots_adjust(left=0.20, right=0.87, top=0.865, bottom=0.075)
    fig.savefig(destino, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Gráfico 4: As seis categorias originais de frequência
# ---------------------------------------------------------------------------


def grafico_04_seis_frequencias(dados, destino):
    """Prevalência (%) e RP vs. 'Nenhuma vez' nas seis categorias originais."""
    _aplicar_estilo_base()
    prev = dados["analise_prevalencia"]
    assoc = dados["analise_associacao"]
    testes = dados["analise_testes"]
    cat = dados["categorias"]

    # Da menor frequência ("Nenhuma vez") à maior ("Mais de uma vez por semana")
    ordem_freq = list(reversed(_ordem_categorias(cat, "freq_religiao")))
    x = np.arange(len(ordem_freq))

    prev_6 = prev[
        (prev["amostra"] == "principal")
        & (prev["agrupamento"] == "seis_categorias")
        & (prev["variavel"] == "total")
    ]
    assoc_6 = assoc[
        (assoc["amostra"] == "principal")
        & (assoc["agrupamento"] == "seis_categorias")
        & (assoc["desfecho"] == "sintomas")
        & (assoc["variavel"] == "total")
    ]

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(13.2, 8.2),
        sharex="col",
        sharey="row",
        gridspec_kw={"hspace": 0.16, "wspace": 0.10, "height_ratios": [1.0, 1.05]},
    )

    for col_idx, ano in enumerate([2013, 2019]):
        ax_top = axes[0, col_idx]
        ax_bot = axes[1, col_idx]

        # Painel superior: Prevalência (%) a partir de 0%
        _limpar_eixo(ax_top, grade_eixo="y")
        ax_top.set_title(f"PNS {ano}", pad=10, fontsize=11)

        vals, err_inf, err_sup, pcts_pop = [], [], [], []
        for freq in ordem_freq:
            r = _buscar_linha(prev_6, ano=ano, participacao=freq)
            v = float(r["prevalencia_pct"])
            vals.append(v)
            err_inf.append(max(0.0, v - float(r["ic_inf"])))
            err_sup.append(max(0.0, float(r["ic_sup"]) - v))
            pcts_pop.append(float(r["participacao_pct"]))

        cores_barras = [COR_CINZA if f == "Nenhuma vez" else COR_AZUL for f in ordem_freq]
        barras = ax_top.bar(
            x, vals, width=0.56, color=cores_barras, edgecolor="#FFFFFF", linewidth=0.8, zorder=3
        )
        ax_top.errorbar(
            x,
            vals,
            yerr=[err_inf, err_sup],
            fmt="none",
            ecolor=COR_TEXTO,
            elinewidth=1.2,
            capsize=3.2,
            zorder=4,
        )
        for bx, v, es in zip(barras, vals, err_sup):
            ax_top.text(
                bx.get_x() + bx.get_width() / 2,
                v + es + 0.35,
                f"{numero(v, 1)}%",
                ha="center",
                va="bottom",
                fontsize=8.2,
                color=COR_TEXTO,
            )
        ax_top.set_ylim(0, 15.8)
        ax_top.set_yticks(range(0, 16, 3))
        ax_top.set_yticklabels([f"{v}%" for v in range(0, 16, 3)])
        if col_idx == 0:
            ax_top.set_ylabel("Prevalência (PHQ-9 ≥ 10)")

        # Painel inferior: RP ajustada e bruta vs. Nenhuma vez (escala log vertical)
        _limpar_eixo(ax_bot, grade_eixo="y")
        ax_bot.set_yscale("log")
        ax_bot.set_ylim(0.58, 1.65)
        yticks_rp = [0.65, 0.8, 1.0, 1.25, 1.5]
        ax_bot.yaxis.set_major_locator(FixedLocator(yticks_rp))
        ax_bot.yaxis.set_major_formatter(
            FixedFormatter([numero(t, 2 if (t * 10) % 1 else 1) for t in yticks_rp])
        )
        ax_bot.yaxis.set_minor_locator(FixedLocator([]))
        ax_bot.axhline(1.0, color=COR_REF, linestyle="--", linewidth=1.1, zorder=1)

        # Referência (Nenhuma vez = 1,0)
        ax_bot.plot(0, 1.0, marker="s", markersize=6.5, color=COR_CINZA, zorder=4)
        ax_bot.text(0, 1.055, "Ref.\n(1,00)", ha="center", va="bottom", fontsize=7.8, color=COR_CINZA)

        for i, freq in enumerate(ordem_freq[1:], start=1):
            r_b = _buscar_linha(assoc_6, ano=ano, categoria=freq, medida="rp_bruta")
            r_a = _buscar_linha(assoc_6, ano=ano, categoria=freq, medida="rp_ajustada")
            if r_b is not None:
                v, lo, hi = r_b["estimativa"], r_b["ic_inf"], r_b["ic_sup"]
                ax_bot.plot([i - 0.14, i - 0.14], [lo, hi], color=COR_LARANJA, linewidth=1.6, zorder=3)
                ax_bot.plot(i - 0.14, v, marker="D", markersize=5.2, markerfacecolor="#FFFFFF",
                            markeredgecolor=COR_LARANJA, markeredgewidth=1.4, zorder=4)
            if r_a is not None:
                v, lo, hi = r_a["estimativa"], r_a["ic_inf"], r_a["ic_sup"]
                ax_bot.plot([i + 0.14, i + 0.14], [lo, hi], color=COR_AZUL, linewidth=1.8, zorder=3)
                ax_bot.plot(i + 0.14, v, marker="o", markersize=6.2, color=COR_AZUL, zorder=4)
                ax_bot.text(
                    i + 0.14,
                    lo * 0.955,
                    numero(v, 2),
                    ha="center",
                    va="top",
                    fontsize=7.9,
                    color=COR_AZUL,
                    fontweight="bold",
                )

        # Teste conjunto de igualdade das seis categorias
        t_aj = _buscar_linha(
            testes,
            ano=ano,
            amostra="principal",
            agrupamento="seis_categorias",
            desfecho="sintomas",
            tipo="categorias",
            variavel="total",
            modelo="ajustado",
            escala="razao",
        )
        if t_aj is not None:
            ax_bot.text(
                0.02,
                0.95,
                f"Teste conjunto (RP ajustada): {p_com_sinal(t_aj['p_valor'])}",
                transform=ax_bot.transAxes,
                ha="left",
                va="top",
                fontsize=8.2,
                color=COR_SUBTEXTO,
                bbox={"boxstyle": "round,pad=0.3", "facecolor": COR_FUNDO_FAIXA, "edgecolor": COR_GRADE},
            )

        rotulos_x = [
            f"{ROTULOS_CURTOS_FREQ[f]}\n({numero(p, 1)}%)"
            for f, p in zip(ordem_freq, pcts_pop)
        ]
        ax_bot.set_xticks(x)
        ax_bot.set_xticklabels(rotulos_x, fontsize=8.1)
        if col_idx == 0:
            ax_bot.set_ylabel("RP vs. Nenhuma vez (escala log)")

    handles = [
        Line2D([0], [0], color=COR_AZUL, marker="o", markersize=6.2, linewidth=1.8,
               label="RP ajustada (IC 95%)"),
        Line2D([0], [0], color=COR_LARANJA, marker="D", markerfacecolor="#FFFFFF",
               markeredgewidth=1.4, markersize=5.2, linewidth=1.6, label="RP bruta (IC 95%)"),
        Line2D([0], [0], color=COR_CINZA, marker="s", markersize=6.2, linewidth=0,
               label="Categoria de referência: Nenhuma vez (RP = 1,0)"),
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.902),
        ncol=3,
        frameon=False,
        fontsize=8.6,
    )

    fig.suptitle(
        "As seis respostas originais de frequência: a relação não é \"quanto mais, melhor\"",
        x=0.02,
        y=0.975,
        ha="left",
        fontsize=12.8,
        fontweight="bold",
    )
    fig.text(
        0.02,
        0.928,
        "Prevalência bruta (%) no topo e RP contra \"Nenhuma vez\" embaixo. "
        "Em 2019, a menor RP ajustada está em 1x/semana (0,77), não em > 1x/semana (0,89); em 2013, p = 0,338.",
        ha="left",
        fontsize=8.6,
        color=COR_SUBTEXTO,
    )
    _adicionar_rodape(
        fig,
        "Entre parênteses no eixo horizontal: percentual ponderado de adultos (≥ 18 anos) em cada resposta. "
        "Rótulos azuis no painel inferior indicam a RP ajustada.\n"
        "Associação transversal, não causa; a PNS não informa a religião; 2013 e 2019 são analisados separadamente.",
        y=0.010,
    )

    fig.subplots_adjust(left=0.075, right=0.98, top=0.818, bottom=0.155)
    fig.savefig(destino, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Gráfico 5: Diferentes cortes de frequência e análises de sensibilidade
# ---------------------------------------------------------------------------


def grafico_05_cortes_e_sensibilidade(dados, destino):
    """Compara os três cortes de frequência (por idade) e as sensibilidades (Total e 60+)."""
    _aplicar_estilo_base()
    assoc = dados["analise_associacao"]
    cat = dados["categorias"]

    faixas = [f for f in _ordem_categorias(cat, "faixa_etaria") if f != "15 a 17 anos"]
    itens_cortes = [("total", "Todos", "Todos (≥ 18 anos)"), *(("faixa_etaria", f, f) for f in faixas)]
    cortes = [
        ("principal", "≥ 1x/semana (principal)", COR_AZUL, "o", 0.22),
        ("alternativo", "≥ 2 a 3x/mês (alternativo)", COR_VERDE, "s", 0.0),
        ("alguma_vez", "≥ 1x/ano (complementar)", COR_LARANJA, "^", -0.22),
    ]

    itens_sens = [
        ("total", "Todos", "principal", "Todos — Principal"),
        ("total", "Todos", "so_proprio", "Todos — Só própria pessoa"),
        ("total", "Todos", "ajuste_fino", "Todos — Ajuste fino"),
        ("total", "Todos", "sem_pos_estratificacao", "Todos — Sem pós-estratificação"),
        ("faixa_etaria", "60 anos ou mais", "principal", "60+ — Principal"),
        ("faixa_etaria", "60 anos ou mais", "so_proprio", "60+ — Só própria pessoa"),
        ("faixa_etaria", "60 anos ou mais", "ajuste_fino", "60+ — Ajuste fino"),
        ("faixa_etaria", "60 anos ou mais", "sem_pos_estratificacao", "60+ — Sem pós-estratificação"),
    ]

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(13.6, 10.0),
        sharey="row",
        gridspec_kw={"wspace": 0.14, "hspace": 0.46, "height_ratios": [1.0, 1.25]},
    )

    # ---- Painel superior (A): 3 cortes de frequência (RP ajustada) ----
    y_cortes = np.arange(len(itens_cortes))[::-1]
    for col_idx, ano in enumerate([2013, 2019]):
        ax = axes[0, col_idx]
        _limpar_eixo(ax, grade_eixo="x")
        _configurar_eixo_log_rp(ax, 0.50, 1.85, [0.5, 0.65, 0.8, 1.0, 1.25, 1.5, 1.8])
        ax.set_title(f"A. Três cortes de frequência — PNS {ano} (RP ajustada)", pad=10, fontsize=10.3)

        for i, (var, grp, _) in enumerate(itens_cortes):
            y = y_cortes[i]
            if i % 2 == 0:
                ax.axhspan(y - 0.45, y + 0.45, color=COR_FUNDO_FAIXA, zorder=0)
            for agrup, _, cor, marcador, dy in cortes:
                r = _buscar_linha(
                    assoc,
                    ano=ano,
                    amostra="principal",
                    agrupamento=agrup,
                    desfecho="sintomas",
                    variavel=var,
                    grupo=grp,
                    medida="rp_ajustada",
                )
                if r is not None:
                    _desenhar_ponto_ic(
                        ax,
                        r["estimativa"],
                        r["ic_inf"],
                        r["ic_sup"],
                        y + dy,
                        cor=cor,
                        marcador=marcador,
                        preenchido=True,
                        tamanho=5.6,
                    )

        ax.set_ylim(-0.6, len(itens_cortes) - 0.4)
        ax.set_xlabel("RP ajustada (escala log; referência = 1,0)", labelpad=4)

    axes[0, 0].set_yticks(y_cortes)
    axes[0, 0].set_yticklabels([it[2] for it in itens_cortes], fontsize=8.8)
    axes[0, 0].tick_params(axis="y", length=0)
    axes[0, 1].tick_params(axis="y", length=0)

    handles_a = [
        Line2D([0], [0], color=cor, marker=m, markersize=5.8, linewidth=1.6, label=rot)
        for _, rot, cor, m, _ in cortes
    ]
    axes[0, 1].legend(
        handles=handles_a,
        loc="upper right",
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor=COR_GRADE,
        fontsize=8.0,
    )

    # ---- Painel inferior (B): Sensibilidades (Total e 60+, RP ajustada e bruta) ----
    y_sens = np.arange(len(itens_sens))[::-1]
    for col_idx, ano in enumerate([2013, 2019]):
        ax = axes[1, col_idx]
        _limpar_eixo(ax, grade_eixo="x")
        _configurar_eixo_log_rp(ax, 0.58, 1.35, [0.6, 0.7, 0.85, 1.0, 1.15, 1.3])
        ax.set_title(
            f"B. Sensibilidade metodológica (Total e 60+) — PNS {ano}", pad=10, fontsize=10.3
        )
        ax.axhline(3.5, color="#94A3B8", linestyle="-", linewidth=0.9, zorder=1)

        for i, (var, grp, amostra, _) in enumerate(itens_sens):
            y = y_sens[i]
            if i % 2 == 0:
                ax.axhspan(y - 0.45, y + 0.45, color=COR_FUNDO_FAIXA, zorder=0)
            r_aj = _buscar_linha(
                assoc,
                ano=ano,
                amostra=amostra,
                agrupamento="principal",
                desfecho="sintomas",
                variavel=var,
                grupo=grp,
                medida="rp_ajustada",
            )
            r_br = _buscar_linha(
                assoc,
                ano=ano,
                amostra=amostra,
                agrupamento="principal",
                desfecho="sintomas",
                variavel=var,
                grupo=grp,
                medida="rp_bruta",
            )
            if r_aj is None and r_br is None:
                ax.text(
                    0.98,
                    y,
                    "omitida por sigilo (< 10 pessoas na diferença)",
                    ha="center",
                    va="center",
                    fontsize=8.2,
                    style="italic",
                    color=COR_CINZA,
                    bbox={"boxstyle": "round,pad=0.22", "facecolor": "#FFFFFF", "edgecolor": COR_GRADE},
                )
                continue
            if r_br is not None:
                _desenhar_ponto_ic(
                    ax,
                    r_br["estimativa"],
                    r_br["ic_inf"],
                    r_br["ic_sup"],
                    y + 0.16,
                    cor=COR_LARANJA,
                    marcador="D",
                    preenchido=False,
                    tamanho=5.0,
                )
            if r_aj is not None:
                _desenhar_ponto_ic(
                    ax,
                    r_aj["estimativa"],
                    r_aj["ic_inf"],
                    r_aj["ic_sup"],
                    y - 0.16 if r_br is not None else y,
                    cor=COR_AZUL,
                    marcador="o",
                    preenchido=True,
                    tamanho=5.8,
                )

        ax.set_ylim(-0.6, len(itens_sens) - 0.4)
        ax.set_xlabel("Razão de prevalência (escala log; referência = 1,0)", labelpad=4)

    axes[1, 0].set_yticks(y_sens)
    axes[1, 0].set_yticklabels([it[3] for it in itens_sens], fontsize=8.6)
    axes[1, 0].tick_params(axis="y", length=0)
    axes[1, 1].tick_params(axis="y", length=0)

    handles_b = [
        Line2D([0], [0], color=COR_AZUL, marker="o", markersize=6.0, linewidth=1.8,
               label="RP ajustada"),
        Line2D([0], [0], color=COR_LARANJA, marker="D", markerfacecolor="#FFFFFF",
               markeredgewidth=1.4, markersize=5.0, linewidth=1.6,
               label="RP bruta (não repetida em ajuste fino)"),
    ]
    fig.legend(
        handles=handles_b,
        loc="upper center",
        bbox_to_anchor=(0.60, 0.515),
        ncol=2,
        frameon=False,
        fontsize=8.4,
    )

    fig.suptitle(
        "Robustez dos resultados: outros cortes de participação e análises de sensibilidade",
        x=0.02,
        y=0.975,
        ha="left",
        fontsize=12.8,
        fontweight="bold",
    )
    fig.text(
        0.02,
        0.938,
        "O padrão por idade se mantém nos três cortes. "
        "Ajuste fino e erro-padrão sem pós-estratificação quase não alteram a RP; restringir à própria pessoa atenua a associação em 60+ (2019).",
        ha="left",
        fontsize=8.7,
        color=COR_SUBTEXTO,
    )
    _adicionar_rodape(
        fig,
        "A sensibilidade sem a entrevista de maior peso difere da principal em no máximo 0,01 na RP (publicada só em síntese por sigilo). "
        "Dados transversais: associação, não causa; a PNS não informa a religião.",
        y=0.01,
    )

    fig.subplots_adjust(left=0.22, right=0.98, top=0.88, bottom=0.11)
    fig.savefig(destino, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Gráfico 6: Comparação com a literatura publicada
# ---------------------------------------------------------------------------


def grafico_06_comparacao_literatura(dados, destino):
    """Compara estimativas do projeto com os dois artigos publicados (PNS 2013 e 2019)."""
    _aplicar_estilo_base()
    lit = dados["analise_literatura"]
    lit = lit[lit["filtro_do_artigo"].astype(bool)].copy()

    # Painel A: Prevalências (%) para Todos (total, frequente, infrequente) nos 3 blocos
    blocos_prev = [
        ("secao", "Jovens 18–24, 2013 (Oliveira et al., 2024)"),
        ("item", "jovens", 2013, "total", "Todos os jovens"),
        ("item", "jovens", 2013, "frequente", "Participa (≥ 2–3x/mês)"),
        ("item", "jovens", 2013, "infrequente", "Abaixo do corte"),
        ("secao", "Jovens 18–24, 2019 (Oliveira et al., 2024)"),
        ("item", "jovens", 2019, "total", "Todos os jovens"),
        ("item", "jovens", 2019, "frequente", "Participa (≥ 2–3x/mês)"),
        ("item", "jovens", 2019, "infrequente", "Abaixo do corte"),
        ("secao", "Idosos 60+, 2019 (PMC11805524)"),
        ("item", "idosos", 2019, "total", "Todos os idosos"),
        ("item", "idosos", 2019, "frequente", "Frequente (≥ 2–3x/mês)"),
        ("item", "idosos", 2019, "infrequente", "Abaixo do corte"),
    ]

    lit_prev = lit[(lit["medida"] == "prevalencia_pct") & (lit["sexo"] == "Todos")]
    lit_rp = lit[lit["medida"].isin(["rp_bruta", "rp_ajustada"])]

    fig, (ax_a, ax_b) = plt.subplots(
        1, 2, figsize=(13.6, 6.8), gridspec_kw={"width_ratios": [1.35, 1.0], "wspace": 0.34}
    )

    # Painel A
    _limpar_eixo(ax_a, grade_eixo="x")
    y_a = np.arange(len(blocos_prev))[::-1]
    ax_a.set_title("A. Prevalência (%) — Publicado vs. Projeto", pad=10, fontsize=10.6)
    ax_a.set_xlim(0, 15.2)
    ax_a.set_xticks(range(0, 16, 2))
    ax_a.set_xticklabels([f"{v}%" for v in range(0, 16, 2)])
    ax_a.set_xlabel("Prevalência de sintomas depressivos (PHQ-9 ≥ 10; eixo a partir de 0%)", labelpad=6)

    item_idx = 0
    for i, it in enumerate(blocos_prev):
        y = y_a[i]
        if it[0] == "secao":
            ax_a.text(
                0.2,
                y,
                it[1],
                ha="left",
                va="center",
                fontsize=8.8,
                fontweight="bold",
                color=COR_TEXTO,
            )
            ax_a.axhline(y - 0.44, color="#E2E8F0", linewidth=0.8, zorder=0)
            continue

        _, estudo, ano, part, _ = it
        if item_idx % 2 == 0:
            ax_a.axhspan(y - 0.46, y + 0.46, color=COR_FUNDO_FAIXA, zorder=0)
        item_idx += 1

        r = _buscar_linha(lit_prev, estudo=estudo, ano=ano, participacao=part)
        if r is not None:
            _desenhar_ponto_ic(
                ax_a,
                r["publicado"],
                r["publicado_ic_inf"],
                r["publicado_ic_sup"],
                y + 0.16,
                cor=COR_LARANJA,
                marcador="D",
                preenchido=False,
                tamanho=5.4,
            )
            _desenhar_ponto_ic(
                ax_a,
                r["projeto"],
                r["projeto_ic_inf"],
                r["projeto_ic_sup"],
                y - 0.16,
                cor=COR_AZUL,
                marcador="o",
                preenchido=True,
                tamanho=6.0,
            )

    yticks_a = [y_a[i] for i, it in enumerate(blocos_prev) if it[0] == "item"]
    ylabels_a = [it[4] for it in blocos_prev if it[0] == "item"]
    ax_a.set_yticks(yticks_a)
    ax_a.set_yticklabels(ylabels_a, fontsize=8.8)
    ax_a.tick_params(axis="y", length=0)
    ax_a.set_ylim(-0.7, len(blocos_prev) - 0.2)

    # Painel B: RP em idosos (infrequente / frequente, escala log)
    _limpar_eixo(ax_b, grade_eixo="x")
    _configurar_eixo_log_rp(ax_b, 0.92, 2.25, [1.0, 1.15, 1.3, 1.5, 1.75, 2.0])
    ax_b.set_title("B. Idosos 60+ (2019): RP infrequente / frequente", pad=10, fontsize=10.6)
    ax_b.set_xlabel("Razão de prevalência (escala log; sentido do artigo; ref. = 1,0)", labelpad=6)

    itens_rp = [
        ("rp_bruta", "RP bruta\n(igual)"),
        ("rp_ajustada", "RP ajustada\n(ajuste diferente)"),
    ]
    y_b = np.array([1.2, 0.2])

    for i, (medida, _) in enumerate(itens_rp):
        y = y_b[i]
        r = _buscar_linha(lit_rp, estudo="idosos", ano=2019, medida=medida)
        if r is not None:
            _desenhar_ponto_ic(
                ax_b,
                r["publicado"],
                r["publicado_ic_inf"],
                r["publicado_ic_sup"],
                y + 0.14,
                cor=COR_LARANJA,
                marcador="D",
                preenchido=False,
                tamanho=6.0,
            )
            ax_b.text(
                r["publicado_ic_sup"] * 1.02,
                y + 0.14,
                f"{numero(r['publicado'], 2)} ({numero(r['publicado_ic_inf'], 2)}–{numero(r['publicado_ic_sup'], 2)})",
                ha="left",
                va="center",
                fontsize=8.2,
                color=COR_LARANJA,
            )
            _desenhar_ponto_ic(
                ax_b,
                r["projeto"],
                r["projeto_ic_inf"],
                r["projeto_ic_sup"],
                y - 0.14,
                cor=COR_AZUL,
                marcador="o",
                preenchido=True,
                tamanho=6.5,
            )
            ax_b.text(
                r["projeto_ic_sup"] * 1.02,
                y - 0.14,
                f"{numero(r['projeto'], 2)} ({numero(r['projeto_ic_inf'], 2)}–{numero(r['projeto_ic_sup'], 2)})",
                ha="left",
                va="center",
                fontsize=8.2,
                color=COR_AZUL,
                fontweight="bold",
            )

    ax_b.set_yticks(y_b)
    ax_b.set_yticklabels([it[1] for it in itens_rp], fontsize=9.0)
    ax_b.tick_params(axis="y", length=0)
    ax_b.set_ylim(-0.65, 1.75)

    # Nota explicativa dentro do painel B
    ax_b.text(
        0.03,
        0.05,
        "Por que a RP ajustada difere?\n"
        "O artigo ajusta também por saúde percebida,\n"
        "doenças, fumo, exercício e apoio social;\n"
        "o projeto ajusta só por variáveis sociodemográficas.",
        transform=ax_b.transAxes,
        ha="left",
        va="bottom",
        fontsize=8.0,
        color=COR_SUBTEXTO,
        linespacing=1.35,
        bbox={"boxstyle": "round,pad=0.45", "facecolor": COR_FUNDO_FAIXA, "edgecolor": COR_GRADE},
    )

    handles = [
        Line2D([0], [0], color=COR_AZUL, marker="o", markersize=6.2, linewidth=1.8,
               label="Projeto (corte inferido: ≥ 2 a 3x/mês, IC 95% logito/log)"),
        Line2D([0], [0], color=COR_LARANJA, marker="D", markerfacecolor="#FFFFFF",
               markeredgewidth=1.4, markersize=5.4, linewidth=1.6,
               label="Publicado nos artigos (IC 95% original)"),
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.52, 0.90),
        ncol=2,
        frameon=False,
        fontsize=8.8,
    )

    iguais = int(lit["valor_igual"].sum())
    ics_iguais = int(lit["ic_igual"].sum())
    total_lit = len(lit)
    fig.suptitle(
        f"Comparação com a literatura publicada na PNS: {iguais} de {total_lit} estimativas pontuais iguais",
        x=0.02,
        y=0.97,
        ha="left",
        fontsize=12.8,
        fontweight="bold",
    )
    fig.text(
        0.02,
        0.918,
        "Prevalências (inclusive por sexo) e RP bruta dos idosos têm o mesmo valor pontual após arredondar; "
        f"o IC é idêntico em {ics_iguais}. A RP ajustada dos idosos difere: o artigo ajusta também por saúde.",
        ha="left",
        fontsize=8.7,
        color=COR_SUBTEXTO,
    )
    _adicionar_rodape(
        fig,
        "O corte foi inferido pelo projeto a partir da distribuição da participação publicada: os artigos não o informam.\n"
        "No painel B, a razão está invertida (infrequente / frequente) para acompanhar o artigo PMC11805524. "
        "Em jovens, os n publicados usam todas as respostas em 2013 e só a própria pessoa em 2019.",
        y=0.014,
    )

    fig.subplots_adjust(left=0.165, right=0.97, top=0.815, bottom=0.165)
    fig.savefig(destino, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Execução completa
# ---------------------------------------------------------------------------


def pasta_graficos(config):
    return Path(config["caminhos"]["resultados"]) / "graficos"


def executar(config=None):
    """Gera todos os gráficos PNG em resultados/graficos/ a partir da camada ouro."""
    config = config or carregar_config()
    dados = carregar_dados_ouro(config)
    pasta = pasta_graficos(config)
    pasta.mkdir(parents=True, exist_ok=True)

    geradores = (
        ("01_panorama_principal.png", grafico_01_panorama_principal),
        ("02_prevalencia_por_idade.png", grafico_02_prevalencia_por_idade),
        ("03_subgrupos_rp.png", grafico_03_subgrupos_rp),
        ("04_seis_frequencias.png", grafico_04_seis_frequencias),
        ("05_cortes_e_sensibilidade.png", grafico_05_cortes_e_sensibilidade),
        ("06_comparacao_literatura.png", grafico_06_comparacao_literatura),
    )

    gerados = []
    for nome, funcao in geradores:
        caminho = pasta / nome
        funcao(dados, caminho)
        gerados.append(caminho)
        print(f"[gráfico]   {caminho.name}")
    return gerados


def main():
    try:
        executar(carregar_config())
    except FileNotFoundError as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
