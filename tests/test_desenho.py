"""Confere src/desenho.py com contas à mão, com o svy e com o statsmodels."""

import numpy as np
import polars as pl
import pytest
import statsmodels.api as sm
import svy
from scipy import stats

from src.desenho import (
    Desenho, ErroEstimacao, Estimativa, benjamini_hochberg, intervalo, intervalo_proporcao,
    teste_wald as wald, valor_p,
)

# Seis pessoas, dois estratos (A e B) com duas UPAs cada. As contas estão nos testes.
ESTRATO = ["A", "A", "A", "B", "B", "B"]
UPA = ["1", "1", "2", "3", "4", "4"]
PESO = [1, 1, 2, 3, 1, 2]
Y = np.array([1, 0, 1, 0, 1, 0])
TODOS = np.ones(6, dtype=bool)


def variancia(desenho, estimativa):
    return desenho.covariancia(estimativa.influencia)[0, 0]


def test_prevalencia_calculada_a_mao():
    # p = (1 + 2 + 1) / 10 = 0,4. Totais de peso x (y - p) por UPA: 0,2; 1,2; -1,2; -0,2.
    # Em cada estrato, os desvios da média são 0,5 e -0,5: 2/1 x (0,25 + 0,25) = 1.
    # Variância = (1 + 1) / 10² = 0,02.
    desenho = Desenho(ESTRATO, UPA, PESO)
    media = desenho.media(Y, TODOS)

    assert media.valor[0] == pytest.approx(0.4)
    assert variancia(desenho, media) == pytest.approx(0.02)
    assert desenho.graus_de_liberdade() == 2


def test_subgrupo_calculado_a_mao_mantem_as_upas_sem_ninguem():
    # Subgrupo: pessoas 1, 2 e 4. p = 1/5 = 0,2. Totais: 0,8 - 0,2 = 0,6; 0; -0,6; 0.
    # Cada estrato soma 2 x (0,3² + 0,3²) = 0,36. Variância = 0,72 / 5² = 0,0288.
    # Sem as UPAs 2 e 4, cada estrato teria uma UPA só e a conta não existiria.
    desenho = Desenho(ESTRATO, UPA, PESO)
    subgrupo = np.array([1, 1, 0, 1, 0, 0], dtype=bool)
    media = desenho.media(Y, subgrupo)

    assert media.valor[0] == pytest.approx(0.2)
    assert variancia(desenho, media) == pytest.approx(0.0288)
    assert desenho.graus_de_liberdade(subgrupo) == 0


def test_pos_estratificacao_calculada_a_mao():
    # Pós-estratos: g1 = pessoas 1, 3 e 4; g2 = 2, 5 e 6. Médias ponderadas de y - p:
    # g1 = (0,6 + 1,2 - 1,2)/6 = 0,1; g2 = (-0,4 + 0,6 - 0,8)/4 = -0,15.
    # Descontadas, os totais por UPA são 0,25; 1,0; -1,5; 0,25.
    # Estratos: 4 x 0,375² = 0,5625 e 4 x 0,875² = 3,0625. Variância = 3,625 / 10².
    desenho = Desenho(ESTRATO, UPA, PESO, pos_estrato=["g1", "g2", "g1", "g1", "g2", "g2"])

    assert variancia(desenho, desenho.media(Y, TODOS)) == pytest.approx(0.03625)


def test_upa_unica_e_comparada_com_a_media_de_todas():
    # O estrato B só tem a UPA 3. Totais de peso x (y - p), com p = 3/7:
    # UPA 1: 4/7 - 3/7 = 1/7; UPA 2: 8/7; UPA 3: -9/7. Média geral: 0.
    # A: 2 x (0,5² + 0,5²) = 1; B: (9/7)² = 81/49. Variância = (1 + 81/49) / 49.
    desenho = Desenho(ESTRATO[:4], UPA[:4], PESO[:4])

    assert desenho.estratos_com_upa_unica == 1
    assert variancia(desenho, desenho.media(Y[:4], TODOS[:4])) == pytest.approx(
        (1 + 81 / 49) / 49)


def test_o_codigo_da_upa_so_vale_dentro_do_estrato():
    repetido = Desenho(ESTRATO, ["1", "1", "2", "1", "2", "2"], PESO)

    assert repetido.n_upas == 4
    assert variancia(repetido, repetido.media(Y, TODOS)) == pytest.approx(0.02)


@pytest.fixture(scope="module")
def amostra():
    """Amostra inventada, com efeito de UPA, pesos desiguais e um subgrupo ausente em
    algumas UPAs."""
    acaso = np.random.default_rng(20261229)
    estrato = np.repeat(np.arange(12), 90)
    upa = np.repeat(np.arange(12 * 6), 15)
    n = len(upa)
    participa = acaso.random(n) < 0.4
    idade = acaso.integers(0, 3, n)
    efeito = acaso.normal(0, 0.5, upa.max() + 1)[upa]
    risco = np.exp(-1.6 + efeito - 0.3 * participa + 0.2 * idade)
    y = (acaso.random(n) < np.minimum(risco, 0.95)).astype(float)
    base = acaso.gamma(2, 1, n) + 0.2
    pos = np.array([f"g{i}" for i in idade * 2 + acaso.integers(0, 2, n)])
    # Calibra o peso para totais escolhidos, como o IBGE faz.
    totais = {g: 500 + 40 * i for i, g in enumerate(np.unique(pos))}
    peso = base * np.array([totais[g] / base[pos == g].sum() for g in pos])
    return {
        "estrato": estrato, "upa": upa, "base": base, "peso": peso, "pos": pos,
        "totais": totais, "y": y, "participa": participa, "idade": idade,
        "grupo": (upa % 5 != 0) & (acaso.random(n) < 0.5),
        "x": np.column_stack([np.ones(n), participa, idade == 1, idade == 2]).astype(float),
    }


def no_svy(a, com_pos):
    dados = pl.DataFrame({
        "estrato": a["estrato"], "upa": a["upa"], "base": a["base"], "peso": a["peso"],
        "pos": a["pos"], "y": a["y"], "grupo": a["grupo"].astype(int),
        "x1": a["x"][:, 1], "x2": a["x"][:, 2], "x3": a["x"][:, 3],
    })
    peso = "base" if com_pos else "peso"
    amostra = svy.Sample(dados, svy.Design(stratum="estrato", psu="upa", wgt=peso))
    return amostra.weighting.poststratify(a["totais"], cells="pos") if com_pos else amostra


@pytest.mark.parametrize("com_pos", [False, True])
@pytest.mark.parametrize("subgrupo", [False, True])
def test_igual_ao_svy(amostra, com_pos, subgrupo):
    a = amostra
    desenho = Desenho(a["estrato"], a["upa"], a["peso"], a["pos"] if com_pos else None)
    dominio = a["grupo"] if subgrupo else np.ones(len(a["y"]), dtype=bool)
    outro = no_svy(a, com_pos)
    onde = {"where": svy.col("grupo") == 1} if subgrupo else {}

    media = desenho.media(a["y"], dominio)
    dele = outro.estimation.mean("y", **onde).to_polars().row(0, named=True)
    assert media.valor[0] == pytest.approx(dele["est"], rel=1e-9)
    assert desenho.erro_padrao(media)[0] == pytest.approx(dele["se"], rel=1e-9)

    for nossa, ajustar in (("poisson", outro.glm.count), ("linear", outro.glm.continuous)):
        modelo = desenho.regressao(a["y"], a["x"], dominio, nossa)
        dele = ajustar("y", x=["x1", "x2", "x3"], **onde).to_polars()
        assert modelo.valor == pytest.approx(dele["est"].to_numpy(), rel=1e-6)
        assert desenho.erro_padrao(modelo) == pytest.approx(dele["se"].to_numpy(), rel=1e-6)


def test_igual_ao_statsmodels_com_um_estrato_so(amostra):
    a = amostra
    um = Desenho(np.zeros(len(a["y"])), a["upa"], a["peso"])
    todos = np.ones(len(a["y"]), dtype=bool)
    nosso = um.regressao(a["y"], a["x"], todos, "poisson")
    modelo = sm.GLM(a["y"], a["x"], family=sm.families.Poisson(), var_weights=a["peso"]).fit(
        cov_type="cluster", cov_kwds={"groups": a["upa"], "use_correction": False}, tol=1e-12)

    g = um.n_upas
    assert nosso.valor == pytest.approx(modelo.params, rel=1e-6)
    assert um.erro_padrao(nosso) == pytest.approx(modelo.bse * np.sqrt(g / (g - 1)), rel=1e-6)


def test_poisson_so_com_participacao_e_a_razao_das_prevalencias(amostra):
    a = amostra
    desenho = Desenho(a["estrato"], a["upa"], a["peso"], a["pos"])
    p1 = desenho.media(a["y"], a["participa"])
    p0 = desenho.media(a["y"], ~a["participa"])
    razao = Estimativa(np.log(p1.valor / p0.valor),
                       p1.influencia / p1.valor - p0.influencia / p0.valor)
    modelo = desenho.regressao(a["y"], a["x"][:, :2], np.ones(len(a["y"]), bool), "poisson", [1])

    assert modelo.valor[0] == pytest.approx(razao.valor[0])
    assert desenho.erro_padrao(modelo)[0] == pytest.approx(desenho.erro_padrao(razao)[0])


def test_wald_com_um_contraste_e_o_teste_t():
    f, k, gl, p = wald(np.array([0.3]), np.array([[0.01]]), 40)

    assert (f, k, gl) == (pytest.approx(9), 1, 40)
    assert p == pytest.approx(valor_p(0.3, 0.1, 40))


def test_wald_conjunto_calculado_a_mao():
    # Contrastes independentes: qui-quadrado = 2² + 1² = 5. F = 5/2 x (21 - 2 + 1)/21.
    f, k, gl, p = wald(np.array([0.2, 0.3]), np.diag([0.01, 0.09]), 21)

    assert f == pytest.approx(2.5 * 20 / 21)
    assert (k, gl) == (2, 20)
    assert p == pytest.approx(stats.f.sf(f, 2, 20))


def test_intervalos():
    assert intervalo(1, 0.5, 1e9) == pytest.approx((1 - 0.98, 1 + 0.98), abs=1e-4)
    inferior, superior = intervalo_proporcao(0.02, 0.015, 30)
    assert 0 < inferior < 0.02 < superior < 1
    assert np.isnan(intervalo_proporcao(0.0, 0.0, 30)).all()


def test_benjamini_hochberg_calculado_a_mao():
    # Em ordem: 0,01 x 4/1 = 0,04; 0,02 x 4/2 = 0,04; 0,03 x 4/3 = 0,04; 0,5 x 4/4 = 0,5.
    assert benjamini_hochberg([0.5, 0.01, 0.03, 0.02]) == pytest.approx([0.5, 0.04, 0.04, 0.04])


@pytest.mark.parametrize("peso", [[1, 1, 1, 1, 1, 0], [1, 1, 1, 1, 1, np.nan]])
def test_recusa_peso_invalido(peso):
    with pytest.raises(ErroEstimacao, match="peso"):
        Desenho(ESTRATO, UPA, peso)


def test_recusa_modelo_sem_solucao():
    desenho = Desenho(ESTRATO, UPA, PESO)
    repetida = np.column_stack([np.ones(6), np.ones(6)])
    with pytest.raises(ErroEstimacao, match="redundantes"):
        desenho.regressao(Y, repetida, TODOS, "poisson")
    with pytest.raises(ErroEstimacao, match="nenhum caso"):
        desenho.regressao(np.zeros(6), np.ones((6, 1)), TODOS, "poisson")
