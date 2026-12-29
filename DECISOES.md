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
