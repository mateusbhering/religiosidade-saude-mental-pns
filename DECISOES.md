# Decisões

| Data | Decisão | Motivo |
|---|---|---|
| 2026-12-29 | Construir e testar localmente; Databricks Free Edition só no fim | Pedido do autor |
| 2026-12-29 | Repositório público no GitHub, com confirmação do autor a cada etapa | Pedido do autor |
| 2026-12-29 | Commits no padrão Conventional Commits, em português | Pedido do autor |
| 2026-12-29 | Commits assinados com o e-mail `noreply` do GitHub | Repositório público: evita expor o e-mail pessoal |
| 2026-12-29 | PDFs de artigos e microdados ficam fora do Git | Só as referências são versionadas |
| 2026-12-29 | Time: Claude Opus 5.6 desenvolve, GPT-6.3 Astra revisa, Gemini 4 faz gráficos, dashboard e textos | Ver `PLANO.md`, seção 2 |
| 2026-12-29 | Python 3.12.16, instalado dentro da pasta pelo uv 0.14.0 | A máquina só tem o 3.15. O 3.12 é aceito pelo PySpark 4.1 (3.10 ou mais novo) e é a série do serverless do Databricks (ambientes 4 a 6) |
| 2026-12-29 | PySpark 4.1.1 com Delta Lake 4.3.1, no Java 17 | Combinação apoiada em três fontes oficiais: [tabela de compatibilidade do Delta](https://docs.delta.io/releases/) (4.3.x com Spark 4.0 e 4.1), [notas da versão 4.3.1](https://github.com/delta-io/delta/releases/tag/v4.3.1) (compilado sobre o Spark 4.1.0) e limites do pacote no PyPI (`pyspark<=4.1.1`). Há versões mais novas (Delta 4.5.0 com Spark 4.3), mas a tabela oficial ainda não as lista |
| 2026-12-29 | NumPy 2.3.4, pandas 2.3.3, PyArrow 21.0.0, SciPy 1.16.3, statsmodels 0.14.5, Matplotlib 3.10.6, PyYAML 6.0.3 e pytest 8.4.2 | Mesmas versões do [ambiente serverless 6 do Databricks](https://docs.databricks.com/aws/en/release-notes/serverless/environment-version/six), para reduzir diferenças se o projeto for levado para lá |
| 2026-12-29 | Streamlit 1.69.0 | Versão atual, compatível com o pandas e o PyArrow escolhidos |
| 2026-12-29 | `requirements.in` lista as dependências diretas; `requirements.txt` é gerado dele com `uv pip compile` e fixa também as indiretas | Reconstruir o mesmo ambiente depois. Só o `requirements.in` é editado à mão |
| 2026-12-29 | Caminhos em `config/config.yaml`, relativos à raiz; a variável `PNS_CONFIG` aponta para outro arquivo | Trocar os caminhos no Databricks sem mexer no código |
| 2026-12-29 | Metastore local persistente (Hive com Derby), dentro de `data/` | As tabelas podem ser lidas pelo nome em outra execução, como no Databricks. Limite: o Derby aceita um processo por vez, então o dashboard e o pipeline não podem usar o metastore juntos |
| 2026-12-29 | Microdados da PNS 2013 na versão de 25/08/2020 (`PNS_2013.zip`) | É a única na pasta de dados do [FTP do IBGE](https://ftp.ibge.gov.br/PNS/2013/Microdados/). Já traz os pesos recalculados pela projeção da população revisada em 2018, a mesma usada na PNS 2019, o que permite comparar os anos |
| 2026-12-29 | Pesos antigos de 2013 (`Projecoes_Anteriores/`) não foram baixados | Foram substituídos pelos atuais. Um estudo feito antes de 25/08/2020 pode ter usado os antigos: lembrar disso ao comparar resultados |
| 2026-12-29 | Microdados da PNS 2019 na versão de 25/05/2022 (`PNS_2019_20220525.zip`) | É a única na pasta de dados do [FTP do IBGE](https://ftp.ibge.gov.br/PNS/2019/Microdados/) e a última citada no histórico de atualizações, que incluiu a variável Y008 |
| 2026-12-29 | Dicionário e arquivos de leitura: 30/09/2020 para 2013 e 30/05/2022 para 2019 | São os únicos publicados. A data do nome é posterior à dos microdados nos dois anos. O histórico explica a de 2013 (descrição da variável E01501), mas não cita a de 30/05/2022 |
| 2026-12-29 | Questionário de 2013: o do FTP, não o `doc2962` da biblioteca do IBGE | O histórico informa que o do FTP foi adequado ao dicionário em 25/08/2020 |
| 2026-12-29 | Questionário de 2019: `doc5569`. O `doc5591`, indicado pelo autor, é o manual de entrevista | Conferido abrindo os dois: o `doc5569` tem 80 páginas e o `doc5591`, 393, com as instruções ao entrevistador. A pergunta M19a está nos dois. O FTP não tem o questionário de 2019 |
| 2026-12-29 | Incluído o manual de entrevista de 2013 (`doc2963`, 286 páginas) | Permite comparar as instruções da pergunta sobre religião nos dois anos |
| 2026-12-29 | Não baixados: tabelas de divulgação, deflatores, CNAE, COD e notas técnicas gerais | Tratam de rendimento, ocupação, antropometria e formato das tabelas, que não entram na análise prevista |
| 2026-12-29 | Endereços em `config/fontes_ibge.yaml`; origem, datas (UTC), tamanho e SHA-256 em `manifesto/downloads_ibge.json`, versionado | Quem clonar o repositório baixa os mesmos arquivos ou é avisado de que o IBGE os mudou |
| 2026-12-29 | O download para no primeiro erro e não aceita redirecionamento nem hash diferente do manifesto | Nenhum dado é trocado sem alguém perceber |
| 2026-12-29 | Nos três PDFs da biblioteca do IBGE, o tamanho não foi conferido com o servidor pelo programa | O servidor não envia o cabeçalho `Content-Length`; o manifesto marca `tamanho_conferido_com_servidor: false`. O programa confere o início e o fim do PDF. À parte, o tamanho dos três coincide com o que aparece no cabeçalho `ETag` |
| 2026-12-29 | `requests` 2.34.2 passa a ser dependência direta | Já estava instalado, na mesma versão, como dependência do Streamlit |
