"""Estimativas com peso, estrato e UPA, por linearização de Taylor.

Só usa NumPy e SciPy: não depende do Spark nem do restante do projeto.

A ideia: cada estimativa (média, razão, coeficiente) é aproximada por uma soma sobre
as pessoas. A parcela de cada uma é a sua influência. O erro-padrão vem de quanto o
total das influências varia entre as UPAs de um mesmo estrato.

Um subgrupo é um domínio: quem está fora tem influência zero, mas continua na amostra,
e todas as UPAs e estratos seguem na conta.
"""

from dataclasses import dataclass

import numpy as np
from scipy import stats


class ErroEstimacao(Exception):
    """A conta não tem solução com estes dados. A mensagem explica o motivo."""


@dataclass
class Estimativa:
    """Valores estimados e a influência de cada pessoa (uma linha) em cada valor."""

    valor: np.ndarray
    influencia: np.ndarray


class Desenho:
    """Amostra de UPAs dentro de estratos, com pós-estratificação opcional.

    O peso já deve estar calibrado. Com `pos_estrato`, o erro-padrão desconta a parte da
    variação que a calibração elimina, como faz a função postStratify do R.
    """

    def __init__(self, estrato, upa, peso, pos_estrato=None):
        self.peso = np.asarray(peso, dtype=float)
        if not (np.isfinite(self.peso).all() and (self.peso > 0).all()):
            raise ErroEstimacao("há peso ausente, zero ou negativo")
        estratos, self._estrato = np.unique(np.asarray(estrato, dtype=str), return_inverse=True)
        _, codigo_upa = np.unique(np.asarray(upa, dtype=str), return_inverse=True)
        # O código da UPA só vale dentro do estrato.
        pares = self._estrato * (codigo_upa.max() + 1) + codigo_upa
        _, primeira, self.upa_da_pessoa = np.unique(pares, return_index=True, return_inverse=True)
        self.estrato_da_upa = self._estrato[primeira]
        self.n_estratos = len(estratos)
        self.n_upas = len(primeira)
        self._upas_por_estrato = np.bincount(self.estrato_da_upa, minlength=self.n_estratos)
        self.estratos_com_upa_unica = int((self._upas_por_estrato == 1).sum())
        self._pos = None
        if pos_estrato is not None:
            _, self._pos = np.unique(np.asarray(pos_estrato, dtype=str), return_inverse=True)
            self._peso_pos = np.bincount(self._pos, self.peso)

    def covariancia(self, influencia):
        """Matriz de covariância dos valores que têm estas influências."""
        parcelas = self.peso[:, None] * influencia
        if self._pos is not None:
            medias = _somar(parcelas, self._pos, len(self._peso_pos)) / self._peso_pos[:, None]
            parcelas = parcelas - self.peso[:, None] * medias[self._pos]
        totais = _somar(parcelas, self.upa_da_pessoa, self.n_upas)

        n = self._upas_por_estrato
        centros = _somar(totais, self.estrato_da_upa, self.n_estratos) / n[:, None]
        # UPA única: não há com quem comparar no estrato, então usa a média de todas
        # (opção "adjust" do pacote survey do R).
        centros[n == 1] = totais.mean(axis=0)
        fator = np.where(n > 1, n / np.maximum(n - 1, 1), 1.0)
        desvios = (totais - centros[self.estrato_da_upa]) * np.sqrt(
            fator[self.estrato_da_upa])[:, None]
        return desvios.T @ desvios

    def erro_padrao(self, estimativa):
        return np.sqrt(np.diag(self.covariancia(estimativa.influencia)))

    def graus_de_liberdade(self, dominio=None):
        """UPAs menos estratos, contando só os que têm alguém do subgrupo."""
        if dominio is None:
            return self.n_upas - self.n_estratos
        dominio = np.asarray(dominio, dtype=bool)
        return len(np.unique(self.upa_da_pessoa[dominio])) - len(np.unique(self._estrato[dominio]))

    # Estimadores -------------------------------------------------------------

    def media(self, y, dominio):
        """Média de y no subgrupo. Com y de zeros e uns, é a prevalência."""
        y, dominio = np.asarray(y, dtype=float), np.asarray(dominio, dtype=bool)
        total = self.peso[dominio].sum()
        if total == 0:
            raise ErroEstimacao("subgrupo vazio")
        media = (self.peso[dominio] @ y[dominio]) / total
        return Estimativa(np.array([media]), (dominio * (y - media) / total)[:, None])

    def regressao(self, y, x, dominio, familia, interesse=None):
        """Regressão ponderada no subgrupo: `poisson` (log da razão) ou `linear`.

        x traz a constante. `interesse` escolhe os coeficientes devolvidos.
        """
        dominio = np.asarray(dominio, dtype=bool)
        y, x, w = np.asarray(y, dtype=float)[dominio], x[dominio], self.peso[dominio]
        interesse = np.arange(x.shape[1]) if interesse is None else np.asarray(interesse)
        # Só a escala muda, para a conta ficar bem condicionada.
        w = w / w.mean()
        if familia == "linear":
            informacao = x.T @ (w[:, None] * x)
            beta = _resolver(informacao, x.T @ (w * y))
            esperado = x @ beta
        elif familia == "poisson":
            beta, esperado, informacao = ajustar_poisson(y, x, w)
        else:
            raise ValueError(familia)
        inversa = _resolver(informacao, np.eye(x.shape[1]))[:, interesse]
        influencia = np.zeros((len(dominio), len(interesse)))
        # Divide pelo peso médio porque a informação foi calculada com w reescalado.
        influencia[dominio] = ((y - esperado)[:, None] * (x @ inversa)
                               / self.peso[dominio].mean())
        return Estimativa(beta[interesse], influencia)


def _somar(valores, grupo, n):
    return np.column_stack([
        np.bincount(grupo, coluna, minlength=n) for coluna in valores.T
    ])


def _resolver(matriz, lado_direito):
    # Colunas redundantes dariam um número qualquer: melhor parar.
    if np.linalg.matrix_rank(matriz, hermitian=True) < len(matriz):
        raise ErroEstimacao("o modelo tem colunas redundantes")
    return np.linalg.solve(matriz, lado_direito)


def ajustar_poisson(y, x, w, tolerancia=1e-10, maximo=60):
    """Newton com metade do passo quando a verossimilhança piora."""
    media = (w @ y) / w.sum()
    if media <= 0:
        raise ErroEstimacao("nenhum caso no subgrupo")

    def objetivo(beta):
        linear = x @ beta
        with np.errstate(over="ignore"):
            esperado = np.exp(linear)
        return w @ (y * linear - esperado), esperado

    # Começa com a prevalência geral para todos. Exige a constante na primeira coluna.
    beta = np.zeros(x.shape[1])
    beta[0] = np.log(media)
    atual, esperado = objetivo(beta)
    for _ in range(maximo):
        informacao = x.T @ ((w * esperado)[:, None] * x)
        passo = _resolver(informacao, x.T @ (w * (y - esperado)))
        novo, esperado = objetivo(beta + passo)
        while not novo >= atual - 1e-9 * abs(atual):
            passo = passo / 2
            if np.abs(passo).max() < 1e-14:
                raise ErroEstimacao("a regressão de Poisson não convergiu")
            novo, esperado = objetivo(beta + passo)
        beta, atual = beta + passo, novo
        if np.abs(passo).max() < tolerancia:
            return beta, esperado, x.T @ ((w * esperado)[:, None] * x)
    raise ErroEstimacao("a regressão de Poisson não convergiu")


# Inferência ------------------------------------------------------------------


def intervalo(valor, ep, gl, confianca=0.95):
    margem = stats.t.ppf((1 + confianca) / 2, gl) * ep
    return valor - margem, valor + margem


def intervalo_proporcao(p, ep, gl, confianca=0.95):
    """Calculado no logito, para ficar entre 0 e 1. Sem casos (ou só casos), não existe."""
    if not 0 < p < 1:
        return np.nan, np.nan
    logito = np.log(p / (1 - p))
    limites = intervalo(logito, ep / (p * (1 - p)), gl, confianca)
    return tuple(1 / (1 + np.exp(-limite)) for limite in limites)


def valor_p(valor, ep, gl):
    return 2 * stats.t.sf(abs(valor / ep), gl)


def teste_wald(valor, covariancia, gl):
    """Todos os valores são zero? Devolve (F, graus do numerador, do denominador, p).

    F ajustado de Korn e Graubard (o do Stata), que usa os graus de liberdade do desenho.
    """
    k = len(valor)
    wald = valor @ _resolver(covariancia, valor)
    gl2 = gl - k + 1
    f = gl2 / (gl * k) * wald
    return f, k, gl2, stats.f.sf(f, k, gl2)


def benjamini_hochberg(p):
    """Valores q: a proporção esperada de falsas descobertas ao aceitar cada p."""
    p = np.asarray(p, dtype=float)
    ordem = np.argsort(p)
    q = p[ordem] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum(np.minimum.accumulate(q[::-1])[::-1], 1)
    resultado = np.empty(len(p))
    resultado[ordem] = q
    return resultado
