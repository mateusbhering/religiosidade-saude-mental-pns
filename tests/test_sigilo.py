"""Nenhuma tabela publicada pode revelar uma pessoa, nem pela diferença entre duas partes."""

import pandas as pd
import pytest

from src import analise, sigilo
from src.config import carregar_config
from src.tabelas import ErroPipeline
from tests.base_inventada import CATEGORIAS, montar_base

PLANO = analise.carregar_plano(carregar_config())


@pytest.fixture(scope="module")
def base():
    return montar_base()


@pytest.fixture(scope="module")
def exatas(base):
    return analise.calcular(base, CATEGORIAS, PLANO, processos=2)


@pytest.fixture(scope="module")
def publicas(base, exatas):
    return sigilo.publicar(exatas, base, PLANO)


def arredondadas(exatas):
    """As tabelas como seriam gravadas sem a supressão."""
    return {nome: sigilo._arredondar(nome, t) for nome, t in exatas.items()}


def problemas(tabelas, base):
    return sigilo.conferir(tabelas, base, PLANO)


# O ataque ---------------------------------------------------------------------------


def test_o_ataque_funciona_nas_tabelas_exatas(base, exatas):
    """Por que a regra existe: subtrair duas tabelas exatas devolve uma entrevista."""
    dados = base[(base["ano"] == 2019) & base["na_analise"]]
    alvo = dados.loc[dados["peso"].idxmax()]
    chave = ["agrupamento", "participacao", "variavel", "grupo"]
    prevalencia = exatas["analise_prevalencia"]
    prevalencia = prevalencia[(prevalencia["ano"] == 2019)
                              & (prevalencia["agrupamento"] == "principal")]
    com, sem = (prevalencia[prevalencia["amostra"] == a].set_index(chave)
                for a in ("principal", "sem_maior_peso"))
    diferenca = com["n"] - sem["n"]
    dela = diferenca[diferenca == 1].index.to_frame()

    assert set(dela["participacao"]) == {alvo["participacao_principal"]}
    assert set(dela["grupo"]) >= {alvo["sexo"], alvo["faixa_etaria"], alvo["regiao"]}


def test_depois_de_publicar_o_ataque_nao_acha_ninguem(base, publicas):
    assert problemas(publicas, base) == []
    for nome, tabela in publicas.items():
        if nome != "analise_sensibilidade" and "amostra" in tabela:
            assert "sem_maior_peso" not in set(tabela["amostra"]), nome
    # A síntese não separa anos nem grupos.
    sintese = publicas["analise_sensibilidade"]
    assert "sem_maior_peso" in set(sintese["amostra"])
    assert not {"ano", "variavel", "grupo", "n"} & set(sintese)


# A conferência detecta ------------------------------------------------------------------


def test_detecta_a_repeticao_sem_uma_pessoa(base, exatas):
    tabelas = arredondadas(exatas)
    assert any("sem_maior_peso" in p for p in problemas(tabelas, base))
    with pytest.raises(ErroPipeline, match="sigilo"):
        original = sigilo._suprimir
        try:
            sigilo._suprimir = lambda tabelas: tabelas
            sigilo.publicar(exatas, base, PLANO)
        finally:
            sigilo._suprimir = original


@pytest.mark.parametrize("quantas, revela", [(0, False), (1, True), (9, True), (10, False)])
def test_diferenca_pequena_entre_todos_e_so_proprio(base, exatas, quantas, revela):
    """Só `quantas` mulheres frequentes tiveram a resposta dada por outra pessoa."""
    dados = base[base["ano"] == 2013].copy()
    dados["quem_respondeu"] = "proprio"
    frequentes = dados["participacao_principal"] == "frequente"
    quais = dados.index[frequentes & (dados["sexo"] == "Mulher")][:quantas]
    dados.loc[quais, "quem_respondeu"] = "outra_pessoa"
    # Alguém sem sintomas, para a regra do grupo todo com sintomas não interferir.
    dados.loc[quais, "sintomas_depressivos"] = False

    colunas = {"ano": 2013, "agrupamento": "principal", "variavel": "sexo"}
    linhas = [colunas | {"amostra": amostra, "participacao": p, "grupo": g,
                         "n": parte.sum(), "casos": (parte & dados["sintomas_depressivos"]).sum()}
              for amostra, quem in (("principal", dados["ano"] > 0),
                                    ("so_proprio", dados["quem_respondeu"] == "proprio"))
              for p in ("frequente", "infrequente") for g in ("Homem", "Mulher")
              for parte in [quem & (dados["participacao_principal"] == p) & (dados["sexo"] == g)]]
    revelam = sigilo._variaveis_que_revelam(pd.DataFrame(linhas))
    assert (revelam == {(2013, "so_proprio", "principal", "sexo")}) == revela

    partes = [(2013, x["amostra"], "principal", x["participacao"], (("sexo", x["grupo"]),))
              for x in linhas]
    assert bool(sigilo._conferir_ano(2013, dados, partes, PLANO)) == revela


def test_detecta_diferenca_entre_agrupamentos_e_entre_variaveis(base):
    """Pares que a supressão não olha: a conferência compara todas as partes."""
    dados = base[base["ano"] == 2013].copy()
    # Só três pessoas separam o corte alternativo do principal.
    raras = dados.index[dados["freq_religiao"] == CATEGORIAS["freq_religiao"][2]]
    dados.loc[raras[3:], ["participacao_alternativo"]] = "infrequente"
    partes = [(2013, "principal", corte, "frequente", (("total", "Todos"),))
              for corte in ("principal", "alternativo")]
    achados = sigilo._conferir_ano(2013, dados, partes, PLANO)
    assert len(achados) == 1 and "poucas pessoas separam" in achados[0]

    # Todos do Sul são brancos, e só duas pessoas brancas são de fora do Sul.
    dados["cor_raca"] = "Parda"
    dados.loc[dados["regiao"] == "Sul", "cor_raca"] = "Branca"
    dados.loc[dados.index[dados["regiao"] == "Norte"][:2], "cor_raca"] = "Branca"
    partes = [(2013, "principal", "nenhum", "total", (par,))
              for par in (("regiao", "Sul"), ("cor_raca", "Branca"))]
    assert len(sigilo._conferir_ano(2013, dados, partes, PLANO)) == 1


def test_grupo_em_que_todos_tem_sintomas_revela():
    n, casos = pd.Series([0, 9, 10, 40, 40]), pd.Series([0, 1, 2, 40, 39])
    assert list(sigilo._pequena(n, casos)) == [False, True, False, True, False]


# Arredondamento --------------------------------------------------------------------------


def test_contagens_e_estimativas_saem_arredondadas(base, publicas):
    """O total menos a soma dos grupos seriam as poucas pessoas sem cor ou renda."""
    prevalencia = publicas["analise_prevalencia"]
    assert (prevalencia["n"] % 10 == 0).all()
    assert (prevalencia["populacao"] % 10_000 == 0).all()
    assert (publicas["analise_associacao"]["n_modelo"].dropna() % 10 == 0).all()
    assert sigilo._arredondar("analise_prevalencia", prevalencia.head(4).assign(
        n=[14, 15, 88531, 20], casos=[0, 4, 9, 26]))[["n", "casos"]].fillna(-1).to_numpy().tolist(
        ) == [[10, 0], [20, -1], [88530, -1], [20, 30]]

    estragada = publicas | {"analise_prevalencia": prevalencia.assign(n=prevalencia["n"] + 1)}
    assert any("sem arredondar" in p for p in problemas(estragada, base))
    estragada = publicas | {"analise_prevalencia": prevalencia.assign(
        prevalencia_pct=prevalencia["prevalencia_pct"] + 0.0123)}
    assert any("casas" in p for p in problemas(estragada, base))


def test_arredondar_nao_muda_os_testes_estatisticos(exatas, publicas):
    chave = ["ano", "amostra", "agrupamento", "desfecho", "variavel", "grupo", "categoria", "medida"]
    juntas = publicas["analise_associacao"].merge(exatas["analise_associacao"], on=chave)
    assert len(juntas) == len(publicas["analise_associacao"])
    assert ((juntas["p_valor_x"] < 0.05) == (juntas["p_valor_y"] < 0.05)).all()


def test_contagem_publicavel_omite_de_1_a_9_e_arredonda_o_resto():
    assert [sigilo.contagem_publicavel(v) for v in (0, 1, 9, 10, 14, 26, 88531)] == [
        0, None, None, 10, 10, 30, 88530]
