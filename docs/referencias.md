# Verificação de Referências Bibliográficas

Documento de conferência das referências utilizadas no projeto sobre religiosidade (participação em atividades religiosas coletivas) e sintomas depressivos no Brasil com base na Pesquisa Nacional de Saúde (PNS).

**Critérios adotados nesta verificação:**
- Todos os metadados (autores, título, revista/órgão, ano, DOI/PMID/PMCID) e números citados foram conferidos diretamente em fontes primárias, repositórios institucionais de acesso aberto, arquivos locais oficiais ou APIs oficiais de metadados (Crossref API, PubMed/PMC E-utilities e OpenAlex).
- Nenhum campo foi preenchido de memória.
- Sites que retornaram bloqueio automático (`HTTP 403`, incluindo desafio Cloudflare) não foram contornados; os bloqueios estão documentados na referência correspondente e consolidados na seção [Não confirmadas e restrições de acesso](#não-confirmadas-e-restrições-de-acesso).
- **Nota sobre denominação religiosa e escopo da PNS:** a PNS **não pergunta a religião/denominação** do entrevistado — apenas a frequência de comparecimento a atividades coletivas da sua ou de outra religião (quesito `M19a`). Assim, estudos centrados em católicos ou análises estratificadas por denominação (como as referências 3 e 6) devem figurar no README **apenas como contexto**, nunca como inferência direta sobre grupos denominacionais na PNS.

---

A numeração é a mesma da seção "Referências" do [README](../README.md#referências). As referências 8, 9 e 10 entraram para equilibrar a leitura, com causalidade reversa e resultados nulos: foram escolhidas pelo desenho longitudinal ou por reunirem estudos longitudinais, com texto integral conferido no PMC.

---

## Referências conferidas

### 1. Garssen, Visser & Pool (2021) — Meta-análise de 48 estudos longitudinais ($r = 0{,}08$)

- **Status:** Confirmada integralmente.
- **Campos confirmados:**
  - **Autores:** Bert Garssen, Anja Visser, Grieteke Pool
  - **Título:** *Does Spirituality or Religion Positively Affect Mental Health? Meta-analysis of Longitudinal Studies*
  - **Revista:** *The International Journal for the Psychology of Religion*
  - **Ano / Volume / Páginas:** publicado online em 27/02/2020; edição impressa de 2021, v. 31, n. 1, p. 4–20
  - **DOI:** `10.1080/10508619.2020.1729570`
  - **Números citados confirmados:** **48 estudos longitudinais** (59 amostras independentes; $N_{\text{total}} = 285.907$); tamanho de efeito positivo global pequeno de **$r = 0{,}08$** (IC95%: 0,06 a 0,10; $p < 0{,}001$), equivalente a no máximo 0,6% da variância explicada. Entre os 8 preditores avaliados, apenas participação em atividades religiosas públicas ($r = 0{,}08$; IC95%: 0,04 a 0,11) e importância da religião ($r = 0{,}09$; IC95%: 0,05 a 0,12) foram estatisticamente significativos.
- **URLs de origem dos campos:**
  - Metadados bibliográficos (autores, título, revista, datas, volume, páginas, DOI): `https://api.crossref.org/works/10.1080/10508619.2020.1729570`
  - Resumo e localização do PDF de acesso aberto verde: `https://api.openalex.org/works/https://doi.org/10.1080/10508619.2020.1729570`
  - Texto integral (versão do editor em repositório institucional da Universidade de Groningen, acesso aberto): `https://pure.rug.nl/ws/files/120348641/Does_Spirituality_or_Religion_Positively_Affect_Mental_Health_Meta_analysis_of_Longitudinal_Studies.pdf`
  - *Observação de acesso:* a página da editora (`https://doi.org/10.1080/10508619.2020.1729570` → `tandfonline.com`) retornou `HTTP 403` e não foi contornada.
- **Trecho literal que sustenta os números:**
  > "We summarized 48 longitudinal studies (59 independent samples) using a random effects model. [...] The meta-analysis yielded a significant, but small overall effect size of r = .08 (95% CI: 0.06 to 0.10). Of eight R/S predictors that were distinguished, only participation in public religious activities and importance of religion were significantly related to mental health (r = .08 and r = .09, respectively; 95% CI: 0.04 to 0.11 and 0.05 to 0.12, respectively)." (Resumo, p. 3 do PDF)
- **Desenho do estudo:** Revisão sistemática e meta-análise de efeitos aleatórios restrita a estudos longitudinais prospectivos (intervalo $\ge 3$ meses, $N \ge 50$, com controle do desfecho na linha de base e exclusão de escalas de espiritualidade contaminadas por itens de saúde mental).
- **Limitações:**
  - Excluiu deliberadamente aspectos negativos da religiosidade (luta religiosa, enfrentamento religioso negativo, religiosidade extrínseca), focando apenas em efeitos positivos.
  - Alta heterogeneidade entre estudos ($Q = 686$, $p < 0{,}001$, $I^2 = 92\%$), com grande variedade de instrumentos (muitos sem validação psicométrica robusta).
  - Restrita a artigos publicados em inglês, com forte predomínio dos EUA (36 de 48 estudos) e de participantes cristãos ou ateus, limitando a generalização para outras culturas e religiões.
  - Avaliou apenas efeitos principais lineares (sem interações nem relações curvilíneas) e não incluiu estudos não publicados.
  - Embora longitudinal, estudos observacionais não estabelecem causalidade definitiva (há possibilidade de causalidade bidirecional ou fatores comuns, como ambiente familiar na infância ou fatores genéticos).

---

### 2. Bouwhuis-Van Keulen et al. (2024) — Terapia adaptada à religião/espiritualidade (meta-análise de 23 estudos)

- **Status:** Confirmada integralmente.
- **Campos confirmados:**
  - **Autores:** Annette J. Bouwhuis-Van Keulen, Jurrijn Koelen, Liesbeth Eurelings-Bontekoe, Christien Hoekstra-Oomen, Gerrit Glas
  - **Título:** *The evaluation of religious and spirituality-based therapy compared to standard treatment in mental health care: A multi-level meta-analysis of randomized controlled trials*
  - **Revista:** *Psychotherapy Research* (*Psychotherapy research : journal of the Society for Psychotherapy Research*)
  - **Ano / Volume / Páginas:** publicado online em 24/08/2023; edição impressa de 2024 (março/abril), v. 34, n. 3, p. 339–352
  - **DOI:** `10.1080/10503307.2023.2241626` | **PMID:** `37615090`
  - **Números citados confirmados:** **23 estudos** (ensaios clínicos randomizados; 27 grupos de comparação; $N = 1.499$ pacientes: $n = 768$ em terapia R/S e $n = 731$ em tratamento padrão). Efeito global moderadamente superior da terapia baseada em R/S no pós-tratamento ($g = 0{,}52$; IC95%: 0,24–0,80; $p < 0{,}001$) e no acompanhamento ($g = 0{,}72$; IC95%: 0,22–1,22; $p = 0{,}006$, disponível apenas para sintomas). Separadamente: sintomas pós-tratamento $g = 0{,}44$ ($p < 0{,}01$; na Tabela II consta $0{,}46$ [IC95%: 0,17–0,76]) e funcionamento $g = 0{,}62$ (IC95%: 0,44–0,81; $p < 0{,}001$).
- **URLs de origem dos campos:**
  - Metadados PubMed e resumo oficial: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=37615090&retmode=xml` (página pública: `https://pubmed.ncbi.nlm.nih.gov/37615090/`)
  - Metadados de volume/edição/datas: `https://api.crossref.org/works/10.1080/10503307.2023.2241626`
  - Localização do PDF de acesso aberto: `https://api.openalex.org/works/https://doi.org/10.1080/10503307.2023.2241626`
  - Texto integral (PDF CC BY-NC-ND em repositório da Universidade de Twente): `https://ris.utwente.nl/ws/files/346798539/The_evaluation_of_religious_and_spirituality-based_therapy_compared_to_standard_treatment_in_mental_health_care_A_multi-level_meta-analysis_of_random.pdf`
  - *Observação de acesso:* a URL da editora (`https://doi.org/10.1080/10503307.2023.2241626` → `tandfonline.com`) retornou `HTTP 403` e não foi contornada.
- **Trecho literal que sustenta os números:**
  > "Overall effect sizes obtained from 23 studies and 27 comparison groups indicated that a R/S treatment is moderately more efficacious compared to regular treatments at posttreatment (g = .52, p < .01) and at follow-up (g = .72, p < .01) (only available for symptoms). Results were similar for symptoms (g = .44, p < .01) and functioning (g = .62, p < .01)." (Resumo, PubMed XML e PDF p. 2)
- **Desenho do estudo:** Revisão sistemática e meta-análise multinível (3 níveis, modelo de efeitos aleatórios) apenas de ensaios clínicos randomizados (ECRs) em serviços de saúde mental comparando psicoterapias explicitamente religiosas/espirituais a tratamentos ativos regulares (excluindo lista de espera e intervenções de mindfulness/ioga).
- **Limitações:**
  - Qualidade metodológica média dos 23 estudos incluídos classificada como "bastante pobre" (*rather poor*: escore médio de 19 na PQRS, abaixo do ponto de corte 24 de qualidade adequada; apenas 6 estudos superaram 23).
  - Nos moderadores, o efeito significativo concentrou-se nos estudos de desenho *adicional* (terapia padrão + sessões extras de R/S, $g = 0{,}72$, $p < 0{,}001$), não sendo estatisticamente significativo na comparação *blended* de mesma dose ($g = 0{,}26$; IC95%: $-0{,}34$ a $0{,}86$), nem em sintomas autorrelatados ($g = 0{,}31$; IC95%: $-0{,}03$ a $0{,}66$; significativo apenas em sintomas avaliados por observador e funcionamento).
  - Intervalo de predição amplo e contendo zero para efeito global ($\text{PI} = -0{,}76$ a $1{,}81$) e sintomas ($\text{PI} = -1{,}14$ a $2{,}01$), indicando grande variabilidade esperada em futuros pacientes.
  - Viés de lealdade do pesquisador (*allegiance bias*: apenas 17% dos estudos trataram do tema e em todos eles os autores/supervisores haviam desenvolvido a terapia R/S), ausência de pré-registro da meta-análise, e triagem/extração de dados conduzidas por apenas uma autora.
  - Os resultados aplicam-se a pacientes com forte afiliação religiosa/espiritual (majoritariamente depressão; não significativos para ansiedade ou transtornos alimentares) e não devem ser extrapolados para população geral não religiosa.

---

### 3. VanderWeele et al. (2016) — Frequência religiosa e suicídio em 89.708 enfermeiras dos EUA

- **Status:** Confirmada integralmente (incluindo o número de **36 casos de suicídio**).
- **Campos confirmados:**
  - **Autores:** Tyler J. VanderWeele, Shanshan Li, Alexander C. Tsai, Ichiro Kawachi
  - **Título:** *Association Between Religious Service Attendance and Lower Suicide Rates Among US Women*
  - **Revista:** *JAMA Psychiatry*
  - **Ano / Volume / Páginas:** 2016 (agosto), v. 73, n. 8, p. 845–851
  - **DOI:** `10.1001/jamapsychiatry.2016.1243` | **PMID:** `27367927` | **PMCID:** `PMC7228478`
  - **Números citados confirmados:** **89.708 mulheres** (enfermeiras dos EUA no *Nurses' Health Study*, 1.528.538 pessoas-ano de seguimento entre 1996 e junho de 2010); **36 casos totais de suicídio** confirmados (18 entre quem nunca frequentava, 11 entre menos de 1x/semana e 7 entre $\ge 1\text{x/semana}$). Frequentar cultos $\ge 1\text{x/semana}$ vs. nunca associou-se a taxa cerca de 5 vezes menor de suicídio ($\text{HR} = 0{,}16$; IC95%: 0,06–0,46). *Contexto denominacional:* $\ge 1\text{x/semana}$ vs. menor frequência teve $\text{HR} = 0{,}05$ (IC95%: 0,006–0,48; 1 evento em 322.692 pessoas-ano) entre católicas e $\text{HR} = 0{,}34$ (IC95%: 0,10–1,10; 5 eventos em 292.735 pessoas-ano) entre protestantes ($p = 0{,}05$ para heterogeneidade).
- **URLs de origem dos campos:**
  - Metadados PubMed e resumo: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=27367927&retmode=xml` (página pública: `https://pubmed.ncbi.nlm.nih.gov/27367927/`)
  - Texto integral XML (confirmação dos 36 suicídios, Tabela 2, Tabela 3 e limitações): `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=PMC7228478&retmode=xml` (página pública: `https://pmc.ncbi.nlm.nih.gov/articles/PMC7228478/`)
- **Trecho literal que sustenta os números:**
  > "Our study includes 89,708 participants with 1,528,538 person years. We identified 36 total suicides during follow up." (Texto integral, PMC7228478, Methods)
  > "Using a multivariate Cox proportional hazard model, compared with women who never attended religious services, women who attended once per week or more in 1996 had an approximately five-fold lower rate of suicide with multivariate adjusted hazard ratio of HR=0.16 (95% CI: 0.06–0.45) (Table 2)." (Texto integral, PMC7228478, Results)
- **Desenho do estudo:** Estudo observacional de coorte prospectiva (*Nurses' Health Study*, EUA), com medidas repetidas de frequência a cultos (1992 e 1996), seguimento de mortalidade por suicídio de 1996 a junho de 2010 e regressão proporcional de Cox ajustada por fatores sociodemográficos, estilo de vida, sintomas depressivos, histórico clínico, integração social e frequência prévia em 1992.
- **Limitações:**
  - Estudo **observacional**: mesmo com ajuste amplo e análise de sensibilidade, persiste risco de confundimento residual por variáveis não medidas (personalidade, impulsividade, desesperança ou outros fatores cognitivos).
  - **Número absoluto muito baixo de eventos (36 suicídios em 14 anos)**, gerando intervalos de confiança largos e elevada incerteza estatística, sobretudo nas análises estratificadas por denominação (apenas 1 evento no estrato de católicas frequentes).
  - Possível erro de classificação diferencial do suicídio por denominação (subnotificação em famílias católicas por estigma/proibição moral do suicídio).
  - Baixa generalização externa: amostra composta exclusivamente por enfermeiras dos EUA, majoritariamente brancas (~97–98%) e cristãs, com taxa de suicídio cerca de metade da média das mulheres norte-americanas.
  - **Uso no projeto:** o achado comparando católicas e protestantes entra apenas como contexto, pois a PNS não coleta denominação religiosa.

---

### 4. Moreira-Almeida, Lotufo Neto & Koenig (2006) — Revisão brasileira (*Religiousness and mental health: a review*)

- **Status:** Confirmada integralmente.
- **Campos confirmados:**
  - **Autores:** Alexander Moreira-Almeida, Francisco Lotufo Neto, Harold G. Koenig
  - **Título:** *Religiousness and mental health: a review* (título em português: *Religiosidade e saúde mental: uma revisão*)
  - **Revista:** *Revista Brasileira de Psiquiatria* (atualmente indexada no SciELO como *Brazilian Journal of Psychiatry*)
  - **Ano / Volume / Páginas:** 2006 (setembro), v. 28, n. 3, p. 242–250
  - **DOI:** `10.1590/S1516-44462006005000006` *(nota: o Crossref também registra o DOI do fascículo `10.1590/s1516-44462006000300018`, mas o DOI canônico exibido na página oficial da SciELO é `10.1590/S1516-44462006005000006`)*
  - **Números citados confirmados:** Síntese da revisão sistemática de **850 estudos** sobre religião e saúde mental publicados no século XX (do *Handbook of Religion and Health*, Koenig et al., 2001), atualizada com estudos pós-2000 e pesquisas no Brasil; na seção de depressão, cita a meta-análise de Smith et al. (2003) com **147 investigações independentes** ($N = 98.975$, tamanho de efeito $r = -0{,}096$; maior sob estresse severo, $r = -0{,}152$, do que sob estresse mínimo, $r = -0{,}071$).
- **URLs de origem dos campos:**
  - Texto integral e metadados oficiais (`HTTP 200`): `https://www.scielo.br/j/rbp/a/v6WPG8DFL5ND3gc4bmhsPRF/?lang=en`
  - Confirmação de metadados Crossref: `https://api.crossref.org/works?query.title=Religiousness+and+mental+health+a+review&query.author=Moreira-Almeida&rows=3`
- **Trecho literal que sustenta os números:**
  > "METHOD: The authors present the main studies and conclusions of a larger systematic review of 850 studies on the religion-mental health relationship published during the 20th Century identified through several databases. The present paper also includes an update on the papers published since 2000, including researches performed in Brazil and a brief historical and methodological background." (Resumo, SciELO)
  > "A recent systematic review with meta-analysis summarized the results of 147 independent investigations involving a total of 98,975 subjects on the association between religiousness and depressive symptoms. The authors found that religiousness is modestly but robustly associated with lower level of depressive symptoms (effect size -0.096)." (Texto integral, SciELO, seção *2. Depression*)
- **Desenho do estudo:** Artigo especial de revisão narrativa/síntese de literatura (resumo comentado de revisão sistemática anterior + atualização narrativa pós-2000 incluindo estudos brasileiros identificados via SciELO, LILACS e contato com pesquisadores).
- **Limitações:**
  - **Revisão narrativa** (não é uma revisão sistemática nem meta-análise própria com protocolo replicável ou avaliação formal de risco de viés dos estudos adicionados pós-2000).
  - Publicada em **2006** (baseada principalmente em estudos do século XX, majoritariamente norte-americanos, cristãos e transversais — os próprios autores alertam no texto para o viés de causalidade reversa em estudos transversais: pessoas doentes podem rezar mais e pessoas doentes podem deixar de frequentar cultos).
  - Os próprios autores também reconhecem que a religiosidade pode ser prejudicial em certos contextos (rigidez, pensamento mágico, resistência a psicoterapia ou medicação e vulnerabilidade a abuso espiritual).

---

### 5. Trevisan et al. (2024/2025) — PNS 2019 em idosos brasileiros (`PMC11805524`)

- **Status:** Confirmada integralmente.
- **Campos confirmados:**
  - **Autores:** Frederico Kochen Trevisan, Ritele Hernandez da Silva, Simone Farias Antunez Reis, Marui Weber Corseuil Giehl
  - **Título:** *Prevalence of depressive symptoms and associated factors in Brazilian older adults: 2019 Brazilian National Health Survey*
  - **Revista:** *Cadernos de Saúde Pública*
  - **Ano / Volume / Número / Identificador:** coleção v. 40, n. 12, **2024**, `e00006124` (data de publicação eletrônica no PMC: fevereiro de **2025**)
  - **DOI:** `10.1590/0102-311XEN006124` | **PMID:** `39936741` | **PMCID:** `PMC11805524`
  - **Números citados confirmados:** **$N = 22.728$ idosos** ($\ge 60$ anos; média $70{,}1 \pm 8{,}9$ anos) da PNS 2019; prevalência geral de sintomas depressivos (PHQ-9 $\ge 10$) de **10,7%** (IC95%: 9,9–11,5). Quanto a atividades religiosas: 48,5% ($n = 10.892$) tinham participação frequente e 51,5% ($n = 11.836$) infrequente; prevalência de sintomas depressivos de **9,31%** (IC95%: 8,4–10,3) nos frequentes vs. **12,0%** (IC95%: 11,0–13,2) nos infrequentes; na regressão de Poisson ajustada, a **falta de participação (frequência infrequente) em atividades religiosas** associou-se a maior prevalência de sintomas depressivos com **RP = 1,20** (IC95%: 1,07–1,35; $p = 0{,}003$; bruta: RP = 1,29; IC95%: 1,13–1,47).
- **URLs de origem dos campos:**
  - Metadados e texto integral XML (PMC): `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=PMC11805524&retmode=xml` (página pública: `https://pmc.ncbi.nlm.nih.gov/articles/PMC11805524/`)
- **Trecho literal que sustenta os números:**
  > "This study analyzed data from 22,728 older adults aged 60 or over, who answered the questionnaire for the selected resident." (Texto integral, PMC11805524, Methods)
  > "The overall prevalence of depressive symptoms was 10.7% (95%CI: 9.9; 11.5). Higher PHQ-9 scores were associated with female gender (PR = 2.11, 95%CI: 1.82; 2.44), lack of participation in religious activities (PR = 1.20, 95%CI: 1.07; 1.35)..." (Resumo, PMC11805524)
- **Desenho do estudo:** Estudo observacional transversal de base populacional com dados secundários da PNS 2019 (amostragem probabilística complexa em três estágios), desfecho rastreado pelo PHQ-9 (ponto de corte $\ge 10$) e regressão de Poisson com razões de prevalência (RP) brutas e ajustadas.
- **Limitações:**
  - **Desenho transversal**: não permite estabelecer relação causal nem descartar causalidade reversa (idosos com sintomas depressivos ou limitação funcional podem deixar de frequentar atividades religiosas coletivas).
  - Medidas autorreferidas de sintomas depressivos (PHQ-9 rastreia sintomas nas últimas duas semanas, não substitui diagnóstico clínico) e de morbidades crônicas.
  - Dicotomização da frequência de participação em atividades religiosas (frequente vs. infrequente), perdendo o gradiente das seis categorias originais da PNS (`M19a`).
  - Exclui população idosa institucionalizada (não abrangida pela amostra domiciliar da PNS).

---

### 6. Oviedo et al. (2025) — Terço e bem-estar em 361 católicos praticantes *(artigo original)*

- **Status:** Confirmada integralmente no artigo original (não em notícia).
- **Campos confirmados:**
  - **Autores:** Lluis Oviedo, Berenika Seryczyńska, Magdalena Jelińska, Piotr Roszak, Josefa Torralba, Alfonso M. A. Bruno
  - **Título:** *Is the Rosary Still Relevant? Exploring its Impact on Mental Health and Well-Being: A Multinational Study*
  - **Revista:** *Journal of Religion and Health*
  - **Ano / Volume / Páginas:** publicado online em 07/02/2025; edição impressa de abril de 2025, v. 64, n. 2, p. 1173–1194
  - **DOI:** `10.1007/s10943-025-02265-y` | **PMID:** `39918666`
  - **Números citados confirmados:** **361 participantes** (Itália, Polônia e Espanha; *nota factual:* no corpo do texto, os autores listam 153 questionários da Itália, 115 da Polônia e 94 da Espanha — cuja soma é 362 —, mas reportam consistentemente $N = 361$ no resumo e no texto). Correlações de Pearson fracas a moderadas (apenas correlação transversal): religiosidade mais alta correlacionou-se com menor luta religiosa ($r = -0{,}29$, $p < 0{,}05$), maior empatia ($r = 0{,}24$, $p < 0{,}05$) e maior bem-estar ($r = 0{,}21$, $p < 0{,}05$); luta religiosa correlacionou-se negativamente com bem-estar ($r = -0{,}45$, $p < 0{,}05$). Para a prática do terço especificamente, as maiores correlações foram com "sentir-se menos deprimido" (*feeling less depressed*, $r = 0{,}25$) e "sentir-se otimista sobre o futuro" ($r = 0{,}22$).
- **URLs de origem dos campos:**
  - Metadados PubMed e resumo: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=39918666&retmode=xml` (página pública: `https://pubmed.ncbi.nlm.nih.gov/39918666/`)
  - Metadados Crossref: `https://api.crossref.org/works/10.1007/s10943-025-02265-y`
  - Texto integral (artigo original na Springer, `HTTP 200`): `https://link.springer.com/article/10.1007/s10943-025-02265-y` (via `https://doi.org/10.1007/s10943-025-02265-y`)
- **Trecho literal que sustenta os números:**
  > "The present research based on a broad international sample from three Catholic countries (Italy, Poland and Spain) assesses the extent to which such prayer is linked to subjective well-being, empathy and other expressions of religiosity. The sample size consisted of 361 participants." (Resumo, PubMed XML e Springer)
  > "Looking for the specific correlations of praying Rosary, those scoring higher are: 'feeling less depressed' (r = 0.25); 'feeling optimistic about future' (r = 0.22)..." (Texto integral, Springer, Results)
- **Desenho do estudo:** Estudo observacional transversal exploratório (survey online via Google Drive entre março e junho de 2024), com amostragem não probabilística em cadeia/bola de neve (*chain or network method*), análise de correlações de Pearson, análise de redes (*graphical LASSO*) e análise qualitativa de questões abertas.
- **Limitações:**
  - **Apenas correlação transversal**: não permite inferência causal nem descarta causalidade reversa.
  - **Amostra de conveniência altamente enviesada**: recrutada em movimentos católicos e associações marianas (71% mulheres, ~59% acima de 50 anos, 62,2% com ensino superior), com viés positivo explícito em relação à devoção mariana, reconhecido pelos próprios autores.
  - **Praticamente sem grupo de comparação**: apenas 6% da amostra nunca rezava o terço e 16,3% o faziam ocasionalmente, impedindo comparação robusta com não praticantes.
  - Medidas baseadas exclusivamente em autorrelato e respostas subjetivas.
  - **Uso no projeto:** entra **somente como contexto**, pois trata de amostra católica devota europeia e a PNS não identifica denominação religiosa nem práticas devocionais privadas como o terço.

---

### 7. Pankowski & Wytrychiewicz-Pankowska (2023) — Enfrentamento religioso negativo, depressão e ansiedade na COVID-19 (Parte II)

- **Status:** Confirmada integralmente (DOI encontrado e texto integral verificado).
- **Campos confirmados:**
  - **Autores:** Daniel Pankowski, Kinga Wytrychiewicz-Pankowska
  - **Título:** *Turning to Religion During COVID-19 (Part II): A Systematic Review, Meta-analysis and Meta-regression of Studies on the Relationship between Religious Coping and Mental Health throughout COVID-19*
  - **Revista:** *Journal of Religion and Health*
  - **Ano / Volume / Páginas:** 2023 (janeiro), v. 62, n. 1, p. 544–584
  - **DOI:** `10.1007/s10943-022-01720-4` | **PMID:** `36595190` | **PMCID:** `PMC9808764`
  - **Números citados confirmados:** Revisão sistemática identificou 33 artigos sobre gravidade de sintomas depressivos ($N = 24.644$), 30 sobre ansiedade ($N = 21.368$), 23 sobre estresse, 1 sobre TEPT/estresse peritraumático e 5 sobre saúde mental negativa geral. Nas meta-análises com Brief-RCOPE + HADS (3 estudos cada):
    - **Enfrentamento religioso negativo (nRC) e depressão:** correlação positiva significativa de **$r = 0{,}17$** (IC95%: 0,13 a 0,22; $Z = 7{,}44$; $p < 0{,}001$; $I^2 = 0\%$).
    - **Enfrentamento religioso negativo (nRC) e ansiedade:** correlação positiva significativa de **$r = 0{,}26$** (IC95%: 0,18 a 0,33; $Z = 6{,}66$; $p < 0{,}001$; $I^2 = 43\%$).
    - **Enfrentamento religioso positivo (pRC):** não significativo nem para depressão ($r = -0{,}06$; IC95%: $-0{,}12$ a $0{,}00$; $p > 0{,}05$) nem para ansiedade ($r = -0{,}02$; IC95%: $-0{,}21$ a $0{,}17$; $p > 0{,}05$).
    - Quase metade dos estudos individuais sobre depressão e ansiedade não encontrou relação com enfrentamento religioso.
- **URLs de origem dos campos:**
  - Descoberta e confirmação do DOI: `https://api.crossref.org/works?query.title=Turning+to+Religion+During+COVID-19+Part+II&rows=3`
  - Confirmação PMID/PMCID: `https://api.openalex.org/works/https://doi.org/10.1007/s10943-022-01720-4` e `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=10.1007/s10943-022-01720-4%5BDOI%5D&retmode=json`
  - Texto integral XML (PMC): `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=PMC9808764&retmode=xml` (página pública: `https://pmc.ncbi.nlm.nih.gov/articles/PMC9808764/`)
- **Trecho literal que sustenta os números:**
  > "The meta-analysis conducted for the relationship between severity of depressive symptoms (HADS) and nRC (Brief-RCOPE) included three studies. Studies identified in the literature search as meeting the inclusion criteria were pooled to give a correlation 0.17 [0.13; 0.22] which was statistically significant (Z = 7.44; p < 0.001) (Fig. 2)." (Texto integral, PMC9808764)
  > "The meta-analysis conducted for the relationship between severity of anxiety (HADS) and nRC (Brief-RCOPE) included three studies. Studies identified in the literature search as meeting the inclusion criteria were pooled to give a correlation 0.26 [0.18; 0.33] which was statistically significant (Z = 6.66; p < 0.001) (Fig. 5)." (Texto integral, PMC9808764)
- **Desenho do estudo:** Revisão sistemática pré-registrada (OSF), meta-análise e meta-regressão de estudos observacionais (majoritariamente transversais, além de poucos longitudinais) conduzidos durante a pandemia de COVID-19 (nov/2019–ago/2021).
- **Limitações:**
  - Predomínio de estudos **transversais**: mede coocorrência entre uso da estratégia de enfrentamento e nível simultâneo de sintomas, sem demonstrar direção causal.
  - **Número muito pequeno de estudos em cada meta-análise** (apenas 3 a 4 estudos por combinação de instrumento, frequentemente com sobreposição de amostras entre desfechos).
  - Alta heterogeneidade de instrumentos e relato incompleto de coeficientes de correlação e características amostrais nos estudos primários, impedindo meta-regressões mais amplas.
  - Contexto específico da pandemia de COVID-19 (que pode diferir de períodos não pandêmicos como a PNS 2013/2019).

---

### 8. Maselko et al. (2012) — Causalidade reversa: depressão precoce prediz abandono da frequência religiosa

- **Status:** Confirmada integralmente (metadados XML + texto integral HTML no PMC).
- **Campos confirmados:**
  - **Autores:** Joanna Maselko, R. David Hayward, Alexandra Hanlon, Stephen Buka, Keith Meador
  - **Título:** *Religious Service Attendance and Major Depression: A Case of Reverse Causality?*
  - **Revista:** *American Journal of Epidemiology*
  - **Ano / Volume / Páginas:** 2012, v. 175, n. 6, p. 576–583
  - **DOI:** `10.1093/aje/kwr349` | **PMID:** `22350581` | **PMCID:** `PMC3299417`
  - **Números citados confirmados:** **$n = 2.097$** participantes da coorte de nascimento *National Collaborative Perinatal Project* (1959–2001; idade média de 37 anos no último seguimento); 27% ($n = 567$) preencheram critérios para episódio depressivo maior (EDM) ao longo da vida (31% com início antes dos 18 anos). **Mulheres com início precoce de EDM (antes dos 18 anos) tiveram 1,42 vez mais probabilidade (IC95%: 1,19–1,70)** de parar de frequentar serviços religiosos na vida adulta em comparação com mulheres sem EDM ou com início na vida adulta. **Entre homens, não houve associação significativa.**
- **URLs de origem dos campos:**
  - Metadados e resumo XML (PMC): `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=PMC3299417&retmode=xml`
  - Texto integral HTML (`HTTP 200`): `https://pmc.ncbi.nlm.nih.gov/articles/PMC3299417/`
- **Trecho literal que sustenta os números:**
  > "Data came from 3 follow-up studies of the National Collaborative Perinatal Project birth cohort (mean age = 37 years at last follow-up; n = 2,097; 1959–2001). [...] Women with early MDE onset were 1.42 times more likely (95% confidence interval: 1.19, 1.70) than women with adult-onset MDE or no lifetime MDE to stop attending religious services by the time of the first adult follow-up wave. No significant associations were observed among men." (Resumo, PMC3299417)
- **Desenho do estudo:** Estudo observacional longitudinal baseado em três ondas de acompanhamento de uma coorte de nascimento (*National Collaborative Perinatal Project*, Rhode Island, EUA), com análise por equações de estimação generalizadas (GEE).
- **Limitações:**
  - Amostra regional (coorte de Rhode Island), não representativa da população geral dos EUA nem do Brasil.
  - Frequência religiosa na infância avaliada retrospectivamente (sujeita a viés recordatório: 12% dos participantes com múltiplas ondas mudaram o relato da frequência na infância).
  - Focou apenas em transtorno depressivo maior e não descarta a coexistência de efeitos bidirecionais ao longo da vida.
  - **Relevância para a PNS:** ilustra diretamente por que uma correlação transversal entre "não frequentar cultos" e "mais sintomas depressivos" na PNS pode ser parcialmente explicada pela **saída de pessoas deprimidas das atividades religiosas**, e não apenas por efeito protetor da frequência.

---

### 9. Prati (2024) — Painel longitudinal de 9 anos com RI-CLPM (efeito intrassujeito nulo ou desfavorável)

- **Status:** Confirmada integralmente no texto completo (PMC).
- **Campos confirmados:**
  - **Autor:** Gabriele Prati
  - **Título:** *Is religion beneficial for mental health? A 9-year longitudinal study*
  - **Revista:** *International Journal of Clinical and Health Psychology*
  - **Ano / Volume / Número / Identificador:** 2024, v. 24, n. 3, `100491`
  - **DOI:** `10.1016/j.ijchp.2024.100491` | **PMID:** `39220118` | **PMCID:** `PMC11365415`
  - **Números citados confirmados:** **$N = 8.146$** adultos residentes na Alemanha (GESIS Panel, ondas até 2022; 9 anos de acompanhamento), avaliando 6 dimensões de religiosidade (incluindo frequência a local de culto, oração, importância da religião e participação em organização religiosa) e 3 indicadores de saúde mental (sintomas depressivos, felicidade e satisfação com a vida). Nos modelos *Random Intercept Cross-Lagged Panel Model* (RI-CLPM), **não houve evidência de efeito defasado benéfico** da religião sobre sintomas depressivos; nos poucos caminhos defasados significativos (ex.: 2 de 4 ondas para frequência a local de culto → depressão; 1 de 4 para oração → depressão), o sinal foi **positivo (mais sintomas depressivos)**, sugerindo que correlações entre sujeitos refletem diferenças estáveis tipo traço (*between-person*) e confundidores invariantes no tempo, não efeito causal intrassujeito (*within-person*).
- **URLs de origem dos campos:**
  - Metadados e texto integral XML (PMC): `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=PMC11365415&retmode=xml` (página pública: `https://pmc.ncbi.nlm.nih.gov/articles/PMC11365415/`)
- **Trecho literal que sustenta os resultados:**
  > "Using a large sample of adults residing in Germany from the GESIS Panel study (N = 8146), the random intercept cross-lagged panel model was used. [...] The findings revealed that there is almost no evidence of lagged effects of religion on mental health and limited evidence regarding the role of mental health in influencing the dimensions of religion. [...] Conclusions: The beneficial effect of religion on mental health may have been exaggerated in previous research." (Resumo, PMC11365415)
  > "In summary, there was no evidence of the beneficial effect of religion on depression symptoms." (Texto integral, PMC11365415, Results)
- **Desenho do estudo:** Estudo longitudinal de painel representativo nacional (GESIS Panel, 9 anos) analisado por RI-CLPM, que decompõe variações intrassujeito (mudanças ao longo do tempo na mesma pessoa) de covariâncias entre sujeitos (traços estáveis).
- **Limitações:**
  - Realizado na Alemanha (país de secularização média a alta), o que pode limitar a generalização para países mais religiosos como o Brasil.
  - Avaliou apenas depressão entre os transtornos mentais (sem diagnósticos clínicos formais).
  - Não incluiu variáveis de enfrentamento religioso (positivo/negativo) nem conflitos/lutas religiosas; intervalos entre ondas não foram idênticos para todas as variáveis.

---

### 10. Aggarwal et al. (2023) — Revisão sistemática e meta-análise longitudinal em jovens (10–24 anos): efeito nulo da importância da religião e tendência desfavorável no enfrentamento negativo

- **Status:** Confirmada integralmente no texto completo (PMC).
- **Campos confirmados:**
  - **Autores:** Shilpa Aggarwal, Judith Wright, Amy Morgan, George Patton, Nicola Reavley
  - **Título:** *Religiosity and spirituality in the prevention and management of depression and anxiety in young people: a systematic review and meta-analysis*
  - **Revista:** *BMC Psychiatry*
  - **Ano / Volume / Identificador:** 2023, v. 23, artigo `729`
  - **DOI:** `10.1186/s12888-023-05091-2` | **PMID:** `37817143` | **PMCID:** `PMC10563335`
  - **Números citados confirmados:** Revisão sistemática de **45 estudos longitudinais** e **29 estudos de intervenção** em jovens de **10 a 24 anos**; meta-análise de **$n = 25$ estudos longitudinais de alta qualidade**:
    - **Importância pessoal da religião:** **não se associou significativamente** a sintomas depressivos no geral (**$r = -0{,}024$**; IC95%: $-0{,}053$ a $0{,}004$).
    - **Enfrentamento religioso negativo** (sentir-se abandonado por Deus ou culpá-lo): tendência de associação com **mais sintomas depressivos** ao longo do tempo (**$r = 0{,}09$**; IC95%: $-0{,}009$ a $0{,}188$).
    - **Bem-estar espiritual:** associação protetora pequena (**$r = -0{,}153$**; IC95%: $-0{,}187$ a $-0{,}118$).
- **URLs de origem dos campos:**
  - Metadados e texto integral XML (PMC): `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=PMC10563335&retmode=xml` (página pública: `https://pmc.ncbi.nlm.nih.gov/articles/PMC10563335/`)
- **Trecho literal que sustenta os números:**
  > "Meta-analysis of high-quality longitudinal studies (assessed using Joanna Briggs Institute critical appraisal tools, n = 25) showed a trend towards association of negative religious coping (i.e., feeling abandoned by or blaming God) with greater depressive symptoms over time (Pearson’s r = 0.09, 95% confidence interval (CI) -0.009, 0.188) whereas spiritual wellbeing was protective against depression (Pearson’s r = -0.153, CI -0.187, -0.118). Personal importance of religion was not associated with depressive symptoms overall (Pearson’s r = -0.024, CI-0.053, 0.004)." (Resumo, PMC10563335)
- **Desenho do estudo:** Revisão sistemática pré-registrada (PROSPERO `CRD42021281912`) com avaliação de qualidade (ferramentas JBI) e meta-análise de estudos longitudinais de alta qualidade em adolescentes e adultos jovens (10–24 anos).
- **Limitações:**
  - Escassez de estudos longitudinais em países de baixa e média renda (maioria proveniente de países de alta renda, sobretudo EUA).
  - Qualidade metodológica baixa a moderada na maioria dos estudos primários (especialmente nos de intervenção, que impediram meta-análise), amostras pequenas não representativas e períodos curtos de acompanhamento.
  - Apenas artigos em inglês publicados entre janeiro de 2000 e julho de 2021; triagem inicial de títulos e resumos feita por um único revisor.

---

### 11. Oliveira et al. (2024) — PNS 2013 e 2019 em adultos jovens (18–24 anos)

- **Status:** Confirmada integralmente (leitura direta do PDF oficial + metadados Crossref).
- **Campos confirmados:**
  - **Autores:** Bruno Luciano Carneiro Alves de Oliveira, Fabiana Alves Soares, Priscila de Souza Aquino, Patrícia Neyva da Costa Pinheiro, Gilberto Sousa Alves, Ana Karina Bezerra Pinheiro
  - **Título:** *Prevalência de sintomas depressivos entre adultos jovens no Brasil: resultados da Pesquisa Nacional de Saúde 2013 e 2019* (inglês: *Prevalence of depressive symptoms among young adults in Brazil: Results of the 2013 and 2019 editions of the National Health Survey*)
  - **Revista:** *Revista Brasileira de Epidemiologia*
  - **Ano / Volume / Identificador:** 2024, v. 27, `e240045`
  - **DOI:** `10.1590/1980-549720240045.2`
  - **Números citados confirmados:** **$n = 7.823$** adultos jovens (18–24 anos) na PNS 2013 e **$n = 8.047$** na PNS 2019. Prevalência de sintomas depressivos (PHQ-9 $\ge 10$) quase dobrou: **5,6%** (IC95%: 4,8–6,4) em 2013 para **10,9%** (IC95%: 9,6–12,2) em 2019 (diferença absoluta: +5,3 pontos percentuais; IC95%: 4,5–6,0; $p = 0{,}001$).
    - **Atividades religiosas (Tabela 2 — total):** em 2013, quem participava tinha **6,8%** (IC95%: 5,8–8,1) vs. **4,8%** (IC95%: 3,8–5,4) entre não participantes; em 2019, **10,8%** (IC95%: 8,5–13,1) vs. **10,9%** (IC95%: 9,3–12,6). A mudança absoluta de 2013 para 2019 foi maior entre **não participantes** (+6,1 pp; IC95%: 5,3–7,1; $p = 0{,}001$) do que entre participantes (+4,0 pp; IC95%: 2,9–5,2; $p = 0{,}001$).
    - **Por sexo (Tabelas 3 e 4):** homens — participantes 3,5% → 6,6% (+3,1 pp, $p = 0{,}07$, não significativo) vs. não participantes 2,6% → 6,0% (+3,4 pp, $p = 0{,}001$); mulheres — participantes 9,0% → 14,3% (+5,3 pp, $p = 0{,}005$) vs. não participantes 7,5% → 16,5% (+9,0 pp, $p = 0{,}001$). *(Nota importante para interpretação: em 2013, a prevalência pontual era numericamente maior entre quem participava; em 2019, empatou no total — 10,8% vs. 10,9% —, sendo o diferencial estatístico concentrado no ritmo de aumento 2013–2019.)*
- **URLs/fontes de origem dos campos:**
  - Texto integral e tabelas: PDF oficial do artigo, 12 páginas, lido em cópia local que não faz parte do projeto ([doi:10.1590/1980-549720240045.2](https://doi.org/10.1590/1980-549720240045.2))
  - Confirmação oficial de metadados: `https://api.crossref.org/works/10.1590/1980-549720240045.2`
  - *Observação de acesso:* a URL `https://scielosp.org/pdf/rbepid/2024.v27/e240045/pt` redirecionou (`301`) e retornou `HTTP 403` (recusa de acesso automático; não foi contornada).
- **Trecho literal que sustenta os números:**
  > "Foram incluídos 7.823 adultos jovens (18 a 24 anos) de 2013 e 8.047 de 2019. [...] A prevalência de sintomas depressivos quase dobrou: 10,9% (IC95% 9,6–12,2) em 2019, ante os 5,6% (IC95% 4,8–6,4) em 2013; uma diferença absoluta de 5,3% (4,5–6,0) maior. [...] Em ambos os sexos, o padrão de aumento foi maior para os grupos de 18 a 20 anos; não participantes de atividades religiosas..." (Resumo, p. 1 do PDF)
- **Desenho do estudo:** Estudo observacional transversal repetido (comparação de dois inquéritos transversais independentes, PNS 2013 e PNS 2019), com pesos amostrais e desenho complexo, estratificado por sexo e variáveis sociodemográficas (sem regressão multivariada ajustada entre covariáveis).
- **Limitações:**
  - **Dois cortes transversais independentes** (não acompanha os mesmos indivíduos ao longo do tempo; sem inferência causal).
  - **Análises bivariadas/estratificadas apenas por sexo**: não ajusta participação religiosa simultaneamente por renda, escolaridade, situação conjugal, apoio social não religioso ou comorbidades.
  - Dicotomização de atividades religiosas em "sim/não", omitindo a frequência.
  - PHQ-9 $\ge 10$ é instrumento de rastreio das últimas duas semanas (os autores citam sensibilidade de 77% e especificidade de 85%, sujeito a erro de classificação), além de viés recordatório e exclusão de população institucionalizada.

---

### 12. IBGE (2021) — Manual de Entrevista de Saúde da PNS 2019 (pergunta `M19a`)

- **Status:** Confirmada integralmente no arquivo local (`data/brutos/2019/doc5591.pdf`) e via verificação HTTP da URL oficial do IBGE.
- **Campos confirmados:**
  - **Autor institucional:** Instituto Brasileiro de Geografia e Estatística (IBGE) — Ministério da Economia, Diretoria de Pesquisas, Coordenação de Trabalho e Rendimento
  - **Título:** *Manual de Entrevista de Saúde* (ficha catalográfica, p. 4 do manual / p. 2 do PDF: *Manual Básico da Entrevista. Pesquisa Nacional de Saúde Contínua*)
  - **Local / Ano:** Rio de Janeiro, agosto de **2021** (referente à PNS 2019, conforme Apresentação na p. 5 do manual / p. 3 do PDF)
  - **DOI:** Não aplicável (documento técnico institucional)
  - **Localização exata da pergunta `M19a`:** **página 242** na numeração impressa do manual (**página 240 do arquivo PDF**), dentro do *Módulo M – Informações para futuros contatos, características do trabalho e apoio social* (iniciado na p. 236 do manual / p. 234 do PDF). As **6 categorias de resposta** de `M19a` remetem às instruções do quesito `M16a` na **página 241** do manual (**página 239 do PDF**): `1. Mais de uma vez por semana`, `2. Uma vez por semana`, `3. De 2 a 3 vezes por mês`, `4. Algumas vezes no ano`, `5. Uma vez no ano`, `6. Nenhuma vez`.
  - *(Referência complementar útil no mesmo manual: o bloco do PHQ-9 — questões `N10` a `N18`, "Estados de Depressão" — consta nas páginas **245–247** do manual / **243–245** do PDF, com o aviso explícito: "Importante: Esse teste não diagnostica depressão. Apenas um médico ou um especialista podem fazer o referido diagnóstico".)*
- **URLs/fontes de origem dos campos:**
  - Arquivo local verificado: `data/brutos/2019/doc5591.pdf` (393 páginas; a numeração impressa inicia em 3 na p. 1 do PDF)
  - URL oficial verificada (`HTTP/2 200`, `content-type: application/pdf`): `https://biblioteca.ibge.gov.br/visualizacao/instrumentos_de_coleta/doc5591.pdf`
- **Trecho literal que sustenta o quesito `M19a`:**
  > "M19a - Nos últimos doze meses, com que frequência o(a) Sr(a) compareceu a atividades coletivas da sua religião ou de outra religião? (sem contar com situações como casamento, batizado ou enterro)
  > Veja as instruções do quesito M16a, lembrando que este quesito se refere ao comparecimento do entrevistado a culto ou atividades da sua religião, ou a atividades de outras religiões (não considerar situações como casamento, batizado ou enterro)." (p. 242 do manual / p. 240 do PDF)
- **Natureza do documento:** Instrumento metodológico e operacional oficial de coleta de dados do IBGE para treinamento e orientação de entrevistadores da PNS 2019.
- **Limitações (do quesito `M19a` como medida de religiosidade):**
  - Mede **apenas frequência de comparecimento presencial/coletivo** nos últimos 12 meses (dimensão comportamental pública).
  - **Não identifica filiação/denominação religiosa** (católica, evangélica, espírita, religiões de matriz africana, sem religião etc.).
  - **Não mede** religiosidade privada (oração, leitura, devoção), importância subjetiva da fé, enfrentamento religioso positivo/negativo nem lutas espirituais.
  - Sujeita a viés recordatório de 12 meses e a desejabilidade social.

---

### 13. IBGE — Página/repositório oficial dos microdados da PNS

- **Status:** Confirmada parcialmente — o **repositório oficial de arquivos (FTP/HTTPS)** do IBGE responde normalmente (`HTTP 200`), enquanto a página HTML do portal institucional `www.ibge.gov.br` bloqueia acesso automático via Cloudflare (`HTTP 403`).
- **Campos confirmados (URLs oficiais que respondem `HTTP 200`):**
  - **Órgão:** Instituto Brasileiro de Geografia e Estatística (IBGE)
  - **Diretório oficial raiz da PNS (microdados e documentação geral):** `https://ftp.ibge.gov.br/PNS/` (`HTTP/1.1 200 OK`; contém `2013/`, `2019/`, `Documentacao_Geral/` e `LEIA-ME.pdf`)
  - **Microdados PNS 2019:** `https://ftp.ibge.gov.br/PNS/2019/Microdados/` e `https://ftp.ibge.gov.br/PNS/2019/Microdados/Dados/` (ambos `HTTP 200`; contém `PNS_2019_20220525.zip`, além de `Documentacao/` e `historico_de_atualizacoes_20220525.txt`)
  - **Microdados PNS 2013:** `https://ftp.ibge.gov.br/PNS/2013/Microdados/` e `https://ftp.ibge.gov.br/PNS/2013/Microdados/Dados/` (ambos `HTTP 200`; contém `PNS_2013.zip`, além de `Documentacao/`, `Projecoes_Anteriores/` e `historico_atualizacao_microdados_PNS_2013_20200825.txt`)
- **URLs testadas que NÃO puderam ser abertas automaticamente (ver seção [Não confirmadas](#não-confirmadas-e-restrições-de-acesso)):**
  - `https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html` → `HTTP/2 403` (`cf-mitigated: challenge`, Cloudflare)
  - `https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html?=&t=microdados` → `HTTP/2 403` (`cf-mitigated: challenge`, Cloudflare)
  - `https://pns.icict.fiocruz.br/` e `https://www.pns.icict.fiocruz.br/` → falha de verificação TLS/SSL (nome do host não consta no certificado).
- **Trecho literal / evidência de listagem oficial (`https://ftp.ibge.gov.br/PNS/2019/Microdados/Dados/` e `2013`):**
  > Listagem HTML servida diretamente pelo servidor oficial `ftp.ibge.gov.br` (`HTTP/1.1 200 OK`): em `/PNS/2019/Microdados/Dados/` → `PNS_2019_20220525.zip`; em `/PNS/2013/Microdados/Dados/` → `PNS_2013.zip`.
- **Natureza da fonte:** Repositório oficial público de distribuição de microdados, dicionários de variáveis e documentação técnica da PNS pelo IBGE.
- **Limitações:**
  - Os microdados são arquivos de corte transversal com amostragem complexa (exigem aplicação rigorosa de estrato `V0024`, UPA `UPA_PNS` e peso calibrado do morador selecionado `V00291` — em 2019 — para inferência populacional válida).
  - Entre 2013 e 2019 houve alteração da população-alvo do morador selecionado ($\ge 18$ anos em 2013 vs. $\ge 15$ anos em 2019) e atualizações de projeções populacionais documentadas nos arquivos de histórico de atualização.

---

## Não confirmadas e restrições de acesso

Nenhuma das 13 referências ficou sem confirmação quanto a autores, título, revista/órgão, ano, DOI (quando aplicável) ou números citados — todas foram confirmadas em fontes primárias ou APIs oficiais. Porém, **as URLs específicas abaixo não puderam ser abertas em modo texto** e **não devem ser tratadas como links verificados com conteúdo aberto automaticamente** (caso o README exija links que respondam diretamente, substitua pelas URLs confirmadas acima):

1. **Portal HTML do IBGE para microdados da PNS (Ref. 13):**
   - URLs testadas: `https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html` e `https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html?=&t=microdados`
   - **Motivo:** retornaram `HTTP/2 403` com desafio Cloudflare (`cf-mitigated: challenge`), não contornado.
   - **Alternativa oficial confirmada (`HTTP 200`):** `https://ftp.ibge.gov.br/PNS/` (e subdiretórios `/2013/Microdados/` e `/2019/Microdados/`).
2. **Portal Fiocruz da PNS (teste auxiliar para Ref. 13):**
   - URLs testadas: `https://pns.icict.fiocruz.br/` e `https://www.pns.icict.fiocruz.br/`
   - **Motivo:** erro de verificação de certificado TLS/SSL (`no alternative certificate subject name matches target host name`). Não utilizar como link de microdados no README.
3. **PDF direto no SciELO Saúde Pública (Ref. 11):**
   - URL testada: `https://scielosp.org/pdf/rbepid/2024.v27/e240045/pt`
   - **Motivo:** retornou redirecionamento `301` seguido de `HTTP 403` (recusa de acesso automático, não contornada). Todos os dados da Ref. 11 foram confirmados na cópia local do PDF e no Crossref (`https://api.crossref.org/works/10.1590/1980-549720240045.2`).
4. **Páginas diretas da editora Taylor & Francis (Refs. 1 e 2):**
   - URLs testadas: `https://doi.org/10.1080/10508619.2020.1729570` e `https://doi.org/10.1080/10503307.2023.2241626` (ambas redirecionam para `tandfonline.com`)
   - **Motivo:** retornaram `HTTP 403` (não contornado). Todos os dados das Refs. 1 e 2 foram confirmados via Crossref, PubMed, OpenAlex e pelos PDFs oficiais em repositórios universitários de acesso aberto (`pure.rug.nl` e `ris.utwente.nl`).

### Pontos de atenção para revisão do README (ajustes finos detectados na conferência)

- **Ref. 2 (`PMID 37615090`):** publicada online em 2023, mas a edição definitiva de volume/fascículo no PubMed e no Crossref é **2024** (`34(3): 339–352`). Vale citar como **2024** (ou `2023/2024`) para consistência com o PubMed.
- **Ref. 6 (Oviedo et al., 2025):** citar sempre o artigo original (`10.1007/s10943-025-02265-y`), jamais notícia secundária, deixar claro que se trata de **correlação transversal em amostra de conveniência de católicos praticantes** (com a ressalva de que os autores reportam $N = 361$, embora os subtotais por país no texto somem 362) e usar **apenas como contexto** (a PNS não informa religião).
- **Ref. 5 (`PMC11805524`):** ano do volume/coleção **2024** (*Cad. Saúde Pública* 40(12): e00006124), com publicação eletrônica no PMC em fevereiro de **2025**.
- **Ref. 11 (Oliveira et al., 2024):** em 2019, a prevalência pontual de sintomas depressivos em jovens 18–24 anos foi praticamente igual entre participantes (10,8%) e não participantes (10,9%) de atividades religiosas; o achado do artigo refere-se ao **maior aumento absoluto entre 2013 e 2019** entre não participantes (+6,1 pp vs. +4,0 pp). Evitar afirmar que o artigo encontrou menor prevalência transversal em 2019 no total de jovens.
