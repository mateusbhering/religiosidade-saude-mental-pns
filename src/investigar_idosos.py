"""O que pode afastar a nossa razão ajustada dos idosos da publicada (PMC11805524)?

Uso, depois do pipeline: python -m src.investigar_idosos

Refaz a razão de 2019 (60 anos ou mais) acrescentando, por etapas, as variáveis que o
artigo usou e o projeto não: saúde percebida, número de doenças, fumo, exercício e apoio
social para atividade física. Elas
são lidas direto do microdado, só para esta verificação: não entram na ouro nem no
resultado do projeto. É uma análise não planejada, feita depois de ver a diferença.

Grava resultados/investigacao_idosos.csv, com agregados e os n à dezena. A igualdade com os
n do artigo é conferida com os valores exatos (`n_igual_ao_artigo`). Roda só localmente, sem
Spark.
"""

import re
import sys

import numpy as np
import pandas as pd

from src import conferir_variaveis, ouro
from src.analise import Ano, carregar_plano
from src.config import carregar_config
from src.desenho import intervalo
from src.sigilo import contagem_publicavel
from src.tabelas import ErroPipeline, ler_sem_spark

NUMERO = 2019
# Diagnósticos listados no artigo. "Doença mental" é aproximada por Q11006, que inclui
# outros transtornos, como ansiedade.
DOENCAS = {
    "hipertensao": "Q00201", "diabetes": "Q03001", "colesterol": "Q060", "coracao": "Q06306",
    "avc": "Q068", "asma": "Q074", "artrite": "Q079", "coluna": "Q084", "dort": "Q088",
    "depressao": "Q092", "doenca_mental": "Q11006", "pulmao": "Q11604", "cancer": "Q120",
    "rins": "Q124",
}
OUTRAS = {
    "saude": "N001", "exercicio": "P034", "dias": "P035", "horas": "P03701",
    "minutos": "P03702", "modalidade": "P036", "fumo": "P050", "apoio": "M01601",
}
# Modalidades vigorosas: corrida, ginástica aeróbica, artes marciais, futebol, basquete e
# tênis. O artigo não informa a lista: esta é uma suposição nossa.
VIGOROSAS = {"03", "04", "06", "10", "12", "13", "15"}

# M01601: com que frequência se reuniu com outras pessoas para esporte, exercício ou
# atividade artística. O artigo só diz "frequente" ou "infrequente". O agrupamento foi
# inferido: pelo menos 2 a 3 vezes por mês (1 a 3), que dá as contagens da Tabela 1.
APOIO = {**dict.fromkeys("123", "frequente"), **dict.fromkeys("456", "infrequente")}

# As sete faixas do projeto nas três do artigo (até 1, mais de 1 a 3, mais de 3 salários).
RENDA_ARTIGO = {
    "Até ¼ salário mínimo": "até 1",
    "Mais de ¼ até ½ salário mínimo": "até 1",
    "Mais de ½ até 1 salário mínimo": "até 1",
    "Mais de 1 até 2 salários mínimos": "1 a 3",
    "Mais de 2 até 3 salários mínimos": "1 a 3",
    "Mais de 3 até 5 salários mínimos": "3+",
    "Mais de 5 salários mínimos": "3+",
}

# Tabela 1 do artigo, para saber se cada variável foi refeita certo:
# {item: (coluna, valor, n, %)}.
PUBLICADO = {
    "saúde: muito boa ou boa": ("saude", "boa", 10210, 47.1),
    "saúde: regular": ("saude", "regular", 9777, 41.7),
    "saúde: ruim ou muito ruim": ("saude", "ruim", 2741, 11.2),
    "duas doenças ou mais": ("doencas", "duas ou mais", 12043, 58.1),
    "fuma": ("fuma", "sim", 2680, 11.4),
    "ativo no lazer": ("ativo", "sim", 4211, 19.5),
    "apoio frequente para atividade física": ("apoio", "frequente", 4921, 22.4),
    "renda: até 1 salário mínimo": ("renda_artigo", "até 1", 10250, 41.7),
    "renda: mais de 1 a 3": ("renda_artigo", "1 a 3", 8904, 42.7),
    "renda: mais de 3": ("renda_artigo", "3+", 3571, 15.6),
}

# O corte do artigo e o principal do projeto.
CORTES = ("alternativo", "principal")

SOCIAIS = ["sexo", "idade_artigo", "escolaridade_grupo", "renda_artigo"]
MODELO_FINAL = ("+ doenças, saúde percebida, fumo, exercício e apoio para atividade física "
                "(variáveis do modelo final do artigo)")
MODELOS = {
    "sem ajuste": [],
    "ajuste do projeto": ["sexo", "faixa_renda", "escolaridade_grupo", "cor_raca", "regiao"],
    "sexo, idade, escolaridade e renda, como no artigo": SOCIAIS,
    "+ número de doenças": [*SOCIAIS, "doencas"],
    "+ saúde percebida": [*SOCIAIS, "saude"],
    "+ número de doenças e saúde percebida": [*SOCIAIS, "doencas", "saude"],
    "+ doenças, saúde percebida, fumo e exercício":
        [*SOCIAIS, "doencas", "saude", "fuma", "ativo"],
    MODELO_FINAL: [*SOCIAIS, "doencas", "saude", "fuma", "ativo", "apoio"],
}


def posicoes(input_sas, codigos):
    """Posição e largura de cada código, no arquivo de leitura do IBGE."""
    achados = {
        codigo: (int(inicio) - 1, int(largura))
        for inicio, codigo, largura in re.findall(
            r"@(\d+)\s+(\w+)\s+\$?(\d+)\.", input_sas.read_text(encoding="latin-1"))
    }
    faltam = set(codigos) - set(achados)
    if faltam:
        raise ErroPipeline(f"códigos fora do arquivo de leitura: {sorted(faltam)}")
    return {codigo: achados[codigo] for codigo in codigos}


def ler_idosos(config):
    """Uma linha por entrevista individual de 60 anos ou mais, com os códigos originais."""
    conteudo = conferir_variaveis.carregar_variaveis(config["caminhos"]["variaveis"])
    ano = conteudo["anos"][NUMERO]
    microdados = config["caminhos"]["brutos"] / ano["arquivos"]["microdados"]
    entradas = list((config["caminhos"]["brutos"] / str(NUMERO)).glob("extraidos/*/input_*.sas"))
    if len(entradas) != 1:
        raise ErroPipeline(f"esperava um arquivo de leitura SAS, achei {len(entradas)}")
    codigos = OUTRAS | DOENCAS
    onde = posicoes(entradas[0], codigos.values())
    cortes = {nome: onde[codigo] for nome, codigo in codigos.items()} | {
        nome: (ano["variaveis"][nome]["posicao"] - 1, ano["variaveis"][nome]["largura"])
        for nome in ("upa", "domicilio", "morador", "idade", "entrevista_individual")
    }
    linhas = []
    with open(microdados, encoding="ascii") as arquivo:
        for registro in arquivo:
            def campo(nome):
                inicio, largura = cortes[nome]
                return registro[inicio:inicio + largura].strip()

            if campo("entrevista_individual") == "1" and int(campo("idade")) >= 60:
                linhas.append({nome: campo(nome) for nome in cortes})
    dados = pd.DataFrame(linhas)
    dados["id_pessoa"] = (f"{NUMERO}-" + dados["upa"] + "-" + dados["domicilio"] + "-"
                          + dados["morador"])
    return dados


def construir(dados):
    """As variáveis do artigo, com quem não tem a informação como nulo."""
    saude = dados["saude"].map({"1": "boa", "2": "boa", "3": "regular", "4": "ruim", "5": "ruim"})
    diagnosticos = dados[list(DOENCAS)]
    quantas = (diagnosticos == "1").sum(axis=1)
    # Um diagnóstico em branco (nunca mediu a pressão, por exemplo) conta como "não".
    doencas = np.where(quantas >= 2, "duas ou mais", "até uma")
    numero = {n: pd.to_numeric(dados[n], errors="coerce").fillna(0)
              for n in ("dias", "horas", "minutos")}
    semana = numero["dias"] * (60 * numero["horas"] + numero["minutos"])
    minimo = np.where(dados["modalidade"].isin(VIGOROSAS), 75, 150)
    return pd.DataFrame({
        "id_pessoa": dados["id_pessoa"], "saude": saude, "doencas": doencas,
        "fuma": np.where(dados["fumo"].isin(["1", "2"]), "sim", "não"),
        "apoio": dados["apoio"].map(APOIO),
        "ativo": np.where((dados["exercicio"] == "1") & (semana >= minimo), "sim", "não"),
    })


def renda_do_artigo(faixas):
    """As faixas de renda do artigo. Nulo continua nulo; faixa desconhecida é erro."""
    estranhas = set(faixas.dropna()) - set(RENDA_ARTIGO)
    if estranhas:
        raise ErroPipeline(f"faixas de renda fora do mapa: {sorted(estranhas)}")
    return faixas.map(RENDA_ARTIGO)


def executar(config):
    plano = carregar_plano(config)
    base = ler_sem_spark(config, "ouro", ouro.BASE)
    base = base[base["ano"] == NUMERO]
    novas = construir(ler_idosos(config))
    base = base.merge(novas, on="id_pessoa", how="left", validate="one_to_one")
    base["idade_artigo"] = pd.cut(base["idade"], [59, 69, 79, 200], labels=["60", "70", "80"])
    base["renda_artigo"] = renda_do_artigo(base["faixa_renda"])

    # A mesma classe da análise, com as variáveis novas entre as categorias.
    nomes = {n for modelo in MODELOS.values() for n in modelo}
    nomes |= {f"participacao_{corte}" for corte in CORTES}
    base[list(nomes)] = base[list(nomes)].astype(object)
    categorias = {n: sorted(base[n].dropna().unique()) for n in nomes}
    ano = Ano(base, plano, categorias)
    idosos = ano.analise & ano.igual("faixa_etaria", "60 anos ou mais")
    if len(novas) != idosos.sum():
        raise ErroPipeline("os idosos do microdado não são os da ouro")

    linhas = []
    for nome, (coluna, valor, n_publicado, publicado) in PUBLICADO.items():
        com_valor = idosos & ano.base[coluna].notna().to_numpy()
        parte = ano.desenho.media(ano.igual(coluna, valor), com_valor)
        n = int((com_valor & ano.igual(coluna, valor)).sum())
        # À dezena: os 22.728 idosos menos a soma das rendas exatas seriam os sem renda.
        linhas.append({"tipo": "distribuicao_pct", "item": nome,
                       "n": contagem_publicavel(n), "n_igual_ao_artigo": n == n_publicado,
                       "estimativa": 100 * parte.valor[0], "publicado": publicado})

    for corte in CORTES:
        for nome, ajuste in MODELOS.items():
            linhas.append(_razao(ano, idosos, corte, nome, ajuste))
    tabela = pd.DataFrame(linhas).astype({"n_igual_ao_artigo": "boolean"})[
        ["tipo", "agrupamento", "item", "n", "n_igual_ao_artigo", "estimativa", "ic_inf", "ic_sup", "publicado",
         "inversa", "inversa_ic_inf", "inversa_ic_sup"]]
    tabela.to_csv(config["caminhos"]["resultados"] / "investigacao_idosos.csv", index=False,
                  float_format="%.6g", lineterminator="\n", encoding="utf-8")
    return tabela


def _razao(ano, idosos, corte, nome, ajuste):
    """Infrequente dividido por frequente, como no artigo, e o inverso, como no projeto."""
    y = ano.y["sintomas"]
    dominio = idosos & ano.base[ajuste].notna().all(axis=1).to_numpy()
    colunas = [c for v in ajuste for c in ano.indicadoras(v, dominio)[1]]
    x = np.column_stack([
        np.ones(len(y)), ano.igual(f"participacao_{corte}", "infrequente"), *colunas])
    modelo = ano.desenho.regressao(y, x, dominio, "poisson", [1])
    ep = ano.desenho.erro_padrao(modelo)[0]
    inferior, superior = np.exp(intervalo(
        modelo.valor[0], ep, ano.desenho.graus_de_liberdade(dominio), ano.confianca))
    razao = np.exp(modelo.valor[0])
    publicado = {"sem ajuste": 1.29, MODELO_FINAL: 1.20}.get(nome, np.nan)
    return {
        "tipo": "rp_infrequente_frequente", "agrupamento": corte, "item": nome,
        # À dezena, como nas tabelas da análise: a diferença entre dois modelos são poucas
        # pessoas sem cor ou renda (src/sigilo.py).
        "n": contagem_publicavel(dominio.sum()),
        "estimativa": razao, "ic_inf": inferior, "ic_sup": superior,
        "publicado": publicado if corte == "alternativo" else np.nan,
        "inversa": 1 / razao, "inversa_ic_inf": 1 / superior, "inversa_ic_sup": 1 / inferior,
    }


def main():
    try:
        print(executar(carregar_config()).round(3).to_string(index=False))
    except (ErroPipeline, FileNotFoundError) as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
