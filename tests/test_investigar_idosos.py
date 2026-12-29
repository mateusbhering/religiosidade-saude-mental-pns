"""As variáveis do artigo dos idosos, refeitas a partir dos códigos do IBGE."""

import pandas as pd
import pytest

from src import investigar_idosos as investigar
from src.tabelas import ErroPipeline
from tests.base_inventada import CATEGORIAS


def test_cada_faixa_de_renda_vai_para_a_faixa_certa_do_artigo():
    # Na ordem do IBGE: três faixas até 1 salário, duas de 1 a 3 e duas acima de 3.
    faixas = pd.Series(CATEGORIAS["faixa_renda"])
    assert list(investigar.renda_do_artigo(faixas)) == ["até 1"] * 3 + ["1 a 3"] * 2 + ["3+"] * 2
    assert set(investigar.RENDA_ARTIGO) == set(faixas)


def test_renda_ausente_continua_ausente_e_faixa_desconhecida_para():
    assert investigar.renda_do_artigo(pd.Series([None, "Até ¼ salário mínimo"])).isna().tolist() == [
        True, False]
    with pytest.raises(ErroPipeline, match="Até 1/4"):
        investigar.renda_do_artigo(pd.Series(["Até 1/4"]))


def test_apoio_para_atividade_fisica_agrupa_de_1_a_3():
    n = 7
    dados = pd.DataFrame({nome: [""] * n for nome in (
        "id_pessoa", *investigar.OUTRAS, *investigar.DOENCAS)})
    dados["apoio"] = ["1", "2", "3", "4", "5", "6", ""]
    apoio = investigar.construir(dados)["apoio"]
    assert list(apoio[:6]) == ["frequente"] * 3 + ["infrequente"] * 3
    assert pd.isna(apoio[6])


def test_modelo_final_tem_as_variaveis_do_artigo():
    assert investigar.MODELOS[investigar.MODELO_FINAL] == [
        "sexo", "idade_artigo", "escolaridade_grupo", "renda_artigo", "doencas", "saude", "fuma",
        "ativo", "apoio"]
