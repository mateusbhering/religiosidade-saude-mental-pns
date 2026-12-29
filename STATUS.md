# STATUS — execução do zero

Em 29/12/2026 o repositório foi clonado do GitHub para uma pasta vazia, no commit `426aef5`, e executado de ponta a ponta.

## O que funcionou

| Passo | Resultado |
|---|---|
| `bash scripts/preparar_ambiente.sh` | ambiente criado em 83 s |
| `python -m src.pipeline` | concluído em 114 s; os 13 arquivos do IBGE foram baixados de novo |
| `python -m pytest` | 318 testes passaram, nenhum pulado (147 s) |
| `python -m src.validar_desenho` e `python -m src.investigar_idosos` | terminaram sem erro |
| Segunda execução do pipeline, na mesma pasta | terminou sem erro |
| Dashboard (`streamlit run app.py`) | a primeira aba carregou em navegador sem janela, com gráfico e tabela |
| Comparação com o que está no Git | nenhum arquivo mudou: resultados e gráficos foram reproduzidos |

Os tempos são de um MacBook Air com o `uv` e o Java 17 já instalados e com cache de pacotes. Em uma máquina nova, a preparação demora mais.

## O que falhou ou ficou sem verificar

- **Aviso do Spark ao repetir o pipeline:** a segunda execução registra `HiveAlterHandler: Failed to alter table` (11 linhas) em tabelas `ouro.analise_*`. A primeira não registra. Os resultados continuam iguais aos do Git, mas a causa não foi investigada.
- **Databricks:** nunca foi testado. Os caminhos estão em `config/`, mas isso não garante que o código rode lá.
- **Dashboard:** nesta execução só a primeira aba foi vista. As outras abas e os filtros são cobertos pelos testes automáticos.
- **Intervalos dos artigos:** 24 das 25 estimativas pontuais comparadas batem após arredondar, mas só 5 dos 25 intervalos são idênticos.

## O que você precisa revisar

1. **Corte "2 a 3 vezes por mês":** os artigos não dizem quais respostas contam como participar. O corte foi inferido por reproduzir a distribuição publicada. Os autores podem confirmar.
2. **Razão ajustada dos idosos:** com ajuste só sociodemográfico, o projeto obtém 1,47 e o artigo publica 1,20. Com as variáveis de saúde, fumo, exercício e apoio, chega a 1,21. A diferença que resta parece vir da contagem de doenças, sem confirmação.
3. **Proteção de sigilo é parcial:** combinando três ou mais números, ainda é possível limitar o tamanho de grupos pequenos.
4. **Dados locais:** `data/` não vai para o Git, mas guarda microdados e versões antigas das tabelas Delta. Antes de copiar a pasta do projeto, apague `data/warehouse` e `data/metastore_db`.
5. **Informante de 2013:** a identificação de quem respondeu por si se apoia em boa parte em suposição.
6. **Textos:** leia `README.md` e `RELATORIO.md` antes de divulgar, pois saem com o seu nome.

## Fontes

- Nenhuma referência precisou ser retirada do README.
- A página HTML do IBGE recusou acesso automático (403), por isso o README aponta para `ftp.ibge.gov.br/PNS/`.
- A SciELO recusa acesso automático ao PDF do artigo sobre jovens; os números foram conferidos no PDF que você enviou.
- A Taylor & Francis também recusou (403); a conferência usou repositórios e APIs públicas.
- Uma busca citou uma mudança do IBGE em 2019 na classificação do ensino fundamental não seriado. A nota original não foi encontrada.
