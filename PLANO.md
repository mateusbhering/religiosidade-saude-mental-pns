# PLANO — religiosidade-saude-mental-pns

Situação: **construído e executado do zero**. O que funciona e o que falta revisar está em [STATUS.md](STATUS.md).

## 1. Pergunta e postura

No Brasil, quem participa com mais frequência de atividades religiosas coletivas tem menos sintomas de depressão? Em quais grupos isso aparece e em quais não?

Os dados são transversais: o projeto fala em associação, nunca em causa. Resultados nulos e contrários entram com o mesmo destaque.

## 2. Time de agentes

| Papel | Modelo | Ferramenta | Por quê | Força da evidência |
|---|---|---|---|---|
| Orquestrador: plano, integração, commits, conferência final | Claude Sonnet 5.6 | Claude Code | É a sessão atual | não se aplica |
| Desenvolvimento: ingestão, bronze/prata/ouro, testes, estatística | Claude Opus 5.6 (esforço high) | Claude | 1º em um ranking geral de código; 2º no Terminal-Bench 4.1 (67,2% contra 71,7% do GPT-6.3 Astra) | média, os rankings divergem |
| Revisão independente de código e estatística | GPT-6.3 Astra (xhigh) | Codex | Modelos Astra lideram os rankings de revisão de código; é de outra família que o autor | média |
| Gráficos e dashboard Streamlit | Gemini 4 Neon | Antigravity | Modelo do Google mais bem colocado em código | fraca a média |
| README, RELATORIO e APRENDA | Gemini 4 Carbon | Antigravity | Está entre os primeiros nos rankings de texto | fraca: não há benchmark de documentação técnica em português |
| Referências bibliográficas | Gemini 4 Neon busca, orquestrador confere cada citação na fonte | Antigravity + Claude | Não achei benchmark confiável com os modelos atuais | **nenhuma**: escolha por critério, não por benchmark |

Os números vêm principalmente de agregadores de terceiros, que discordam entre si. Não conferi nas fontes primárias. Nenhum mede PySpark, epidemiologia ou amostragem complexa.

Regras do time:

- Um agente escreve por vez no repositório. Os revisores não editam.
- Cada etapa só avança depois de rodar os testes e passar pela revisão.
- Quem escreveu corrige os apontamentos. Divergências ficam registradas em `DECISOES.md`.
- Todo número do texto sai de um arquivo gerado pelo código. O revisor confere o texto contra esses arquivos.
- Os agentes consomem a cota das assinaturas que você já tem. O projeto não usa nenhum serviço pago.

## 3. Etapas e critério de pronto

| # | Etapa | Quem | Pronto quando |
|---|---|---|---|
| 0 | Repositório, ambiente local, configuração de caminhos | Opus | Spark com Delta grava e lê uma tabela de teste |
| 1 | Download oficial do IBGE (2013 e 2019), dicionários e questionários | Opus | Arquivos íntegros, com origem e hash registrados |
| 2 | Conferência das variáveis e comparação da pergunta sobre religião | Opus, revisão do Astra | Tabela por ano com código, posição, categorias e ausentes, citando o dicionário |
| 3 | Bronze, prata, ouro | Opus | Camadas geradas e contagens conciliadas |
| 4 | Testes | Opus, revisão do Astra | `pytest` verde |
| 5 | Análise (itens 1 a 6 do pedido) | Opus, revisão do Astra | Estimativas com IC de 95% e comparação com a literatura |
| 6 | Gráficos (4 a 6) e dashboard | Gemini Neon | Dashboard abre lendo só a ouro |
| 7 | Textos | Gemini Carbon, revisão do Astra | Números batem com as saídas do código |
| 8 | Execução do zero e `STATUS.md` | Orquestrador | Um comando reconstrói tudo |

## 4. Decisões técnicas propostas

- **Python:** a máquina tem Python 3.15, que o PySpark provavelmente não suporta. Instalar uma versão compatível dentro da pasta do projeto, inclusive o cache de pacotes e dos JARs do Delta. O Java 17 já está instalado.
- **Variância:** o Spark prepara os dados; a estatística com peso, estrato e UPA roda em Python sobre as tabelas prontas, com linearização de Taylor. Testar contra um exemplo calculado à parte.
- **Subgrupos:** estimar como domínios, sem descartar UPAs do desenho.
- **Razão de prevalência:** regressão de Poisson ponderada com variância robusta ao desenho.
- **Idade:** analisar 18 anos ou mais nos dois anos, para comparar. A amostra de 2019 inclui pessoas de 15 a 17.
- **Interação com idade:** teste de Wald conjunto.
- **Comparações múltiplas:** com muitos subgrupos, alguns resultados aparecem por acaso. O relatório vai dizer isso.

## 5. O que já conferi na literatura

**Idosos ([PMC11805524](https://pmc.ncbi.nlm.nih.gov/articles/PMC11805524/)):** confirmado. PHQ-9 de 10 ou mais; 12,0% (IC 11,0 a 13,2) com participação infrequente e 9,3% (IC 8,4 a 10,3) com frequente; n = 22.728, 60 anos ou mais. RP ajustada de 1,20 (1,07 a 1,35).

- O trecho lido do artigo não informa onde ele separa "frequente" de "infrequente". Se mais de um corte for plausível, vou mostrar todos e não escolher o que bate melhor.
- O artigo ajusta também por variáveis de saúde e comportamento. A nossa RP ajustada não deve coincidir.

**Jovens de 18 a 24 ([Oliveira et al., 2024](https://doi.org/10.1590/1980-549720240045.2)):** confirmado na Tabela 2 do PDF. PNS 2019: 10,8% (IC 8,5 a 13,1) entre quem participa de atividades religiosas e 10,9% (IC 9,3 a 12,6) entre quem não participa. PNS 2013: 6,8% (IC 5,8 a 8,1) e 4,8% (IC 3,8 a 5,4), ou seja, prevalência maior entre os participantes.

- A exposição do artigo é "sim/não". O trecho de métodos não diz quais categorias de frequência formam cada grupo.
- O total de 18 a 24 anos em 2019 é 10,9% (IC 9,6 a 12,2).
- Na etapa 2, inferimos pela distribuição da participação que os dois artigos chamam de participante ou frequente quem vai pelo menos duas a três vezes por mês. Os autores não confirmaram. Ver `docs/comparabilidade_religiao.md`.

## 6. Riscos a resolver na construção

1. A pergunta de 2013 pode diferir da de 2019, ou não existir na mesma forma. Nesse caso os anos são analisados separados.
2. Código do peso, do estrato, da UPA e dos módulos: só valem depois de conferidos no dicionário de cada ano.
3. Se um download do IBGE falhar, a etapa para e eu explico. Sem substituição de dados.
4. Causalidade reversa: quem está deprimido pode deixar de frequentar. O desenho não separa os dois sentidos.
5. Participar de atividades coletivas também é conviver em comunidade. Os dados não isolam o componente religioso.

## 7. README (especificação do autor)

O README é a vitrine do projeto: visual caprichado, e alguém de fora precisa entender em 2 minutos.

**Estrutura:**

1. Título, uma frase de resumo e badges só do que foi usado de verdade (Python, PySpark, Delta Lake, Streamlit).
2. A pergunta e por que ela importa.
3. Principais resultados: 3 a 5 frases com números e IC, e o gráfico mais importante logo abaixo.
4. "O que a literatura diz": "Evidências de associação positiva" e "O outro lado", equilibradas, com referências numeradas [1].
5. Arquitetura em Mermaid (IBGE > bronze > prata > ouro > dashboard).
6. Dados e método, em linguagem simples.
7. Imagem do dashboard, só se for captura real.
8. Como rodar, passo a passo.
9. Limitações e o que não dá para concluir.
10. Estrutura de pastas.
11. Referências.
12. Autor: Mateus Bhering, https://mateusbhering.github.io/

**Estilo:** português natural, frases curtas, poucos emojis, sem exagero. Todo resultado próprio sai do código. Separar com clareza o que é resultado do projeto e o que é da literatura.

**Referências:** abrir cada fonte e confirmar autores, título, revista, ano, DOI e o número citado. Nada de memória. O que não for confirmado sai do README e é anotado em `STATUS.md`.

| Tema | Fonte indicada | Ressalva obrigatória |
|---|---|---|
| Meta-análise de 48 estudos longitudinais, r = 0,08 | DOI 10.1080/10508619.2020.1729570 | |
| Terapia adaptada à religião ou espiritualidade, 23 estudos | https://pubmed.ncbi.nlm.nih.gov/37615090/ | |
| Frequência religiosa e suicídio, 89.708 enfermeiras dos EUA | https://pubmed.ncbi.nlm.nih.gov/27367927/ | só 36 casos; observacional |
| Terço e bem-estar, 361 católicos, J Relig Health, 2025, Oviedo e colegas | achar o artigo original, não a notícia | só correlação |
| Enfrentamento religioso negativo, "Turning to Religion During COVID-19 (Part II)", J Relig Health | achar o DOI | |
| Revisão brasileira "Religiousness and mental health: a review" | https://www.scielo.br/j/rbp/a/v6WPG8DFL5ND3gc4bmhsPRF/?lang=en | |
| PNS 2019, idosos | https://pmc.ncbi.nlm.nih.gov/articles/PMC11805524/ | |
| PNS 2013 e 2019, jovens de 18 a 24 | https://scielosp.org/pdf/rbepid/2024.v27/e240045/pt | conferido no PDF enviado pelo autor |
| Manual da PNS 2019, pergunta M19a | https://biblioteca.ibge.gov.br/visualizacao/instrumentos_de_coleta/doc5591.pdf | |
| Página oficial dos microdados da PNS | site do IBGE | |

Os estudos sobre católicos entram só como contexto: a PNS não informa a religião da pessoa.

## 8. Local do projeto, Java e Databricks

- **Java:** não é uma linguagem do projeto. O Spark roda sobre a JVM, então o PySpark local exige Java instalado. O Java 17 já está na máquina.
- **Databricks Free Edition:** o projeto é construído e testado localmente, como pedido. Levar ao Databricks fica como etapa opcional no fim, se o autor quiser. A Free Edition é só serverless e restringe o acesso à internet, então o download do IBGE continuaria local e os arquivos seriam enviados.
