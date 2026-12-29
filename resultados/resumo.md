# Resumo dos resultados

Gerado por `python -m src.analise`. Não edite: os textos do projeto citam estes números.

- **O que é medido:** sintomas depressivos nas duas últimas semanas (PHQ-9 de 10 ou mais). Não é diagnóstico.
- **Quem:** moradores de 18 anos ou mais, com o peso e o desenho amostral da PNS. Entre parênteses, o intervalo de confiança de 95%.
- **Frequente:** foi a atividades religiosas coletivas pelo menos uma vez por semana nos últimos 12 meses. **Infrequente:** todas as outras respostas, inclusive nenhuma vez.
- **Razão de prevalência (RP):** frequente dividido por infrequente. Abaixo de 1, menos sintomas entre os frequentes; acima de 1, mais. A ajustada leva em conta idade, sexo, renda, escolaridade, cor ou raça e região.
- **Limites:** é um retrato de um momento. Mostra associação, não causa: quem está com sintomas pode deixar de frequentar. A PNS não informa a religião da pessoa.
- **Sigilo:** as contagens estão arredondadas à dezena, e partes que isolariam menos de 10 pessoas não aparecem. É uma precaução parcial, não uma garantia: o que ela cobre e o que não cobre está em `docs/analise.md`. Os n exatos por ano estão em `contagens.csv`.

## Resultado principal no total

| Ano | n | n no modelo ajustado | Todos (%) | Frequentes (%) | Infrequentes (%) | Diferença (p.p.) | RP bruta | RP ajustada |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2013 | 60.200 | 60.190 | 7,9 (7,5 a 8,3) | 8,3 (7,7 a 9,0) | 7,6 (7,1 a 8,1) | 0,8 (0,0 a 1,5) | 1,10 (1,00 a 1,21) | 0,98 (0,89 a 1,08) |
| 2019 | 88.530 | 88.500 | 10,8 (10,4 a 11,2) | 10,8 (10,1 a 11,4) | 10,9 (10,4 a 11,3) | -0,1 (-0,9 a 0,6) | 0,99 (0,92 a 1,06) | 0,89 (0,83 a 0,95) |

Valores de p. 2013: diferença em p.p., 0,052; RP bruta, 0,049 (0,052 sem a pós-estratificação); RP ajustada, 0,664; 2019: diferença em p.p., 0,774; RP bruta, 0,775 (0,780 sem a pós-estratificação); RP ajustada, < 0,001.

As prevalências e a RP bruta comparam os grupos como eles são. A RP ajustada compara pessoas parecidas nas outras variáveis e pode levar a outra conclusão. Um p perto de 0,05 muda de lado com variações pequenas no método: não deve ser lido como sim ou não.

## Resultado principal por grupo

Prevalência em cada parte, diferença em pontos percentuais (p.p.) e razão de prevalência (RP), sempre frequente contra infrequente. O q corrige a RP ajustada pelas comparações múltiplas.

### 2013

| Variável | Grupo | n | n no modelo | Frequentes (%) | Infrequentes (%) | Diferença (p.p.) | RP bruta | RP ajustada | q | Precisão |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idade | 18 a 24 anos | 7.820 | 7.820 | 6,9 (5,5 a 8,6) | 5,0 (4,2 a 6,0) | 1,8 (0,1 a 3,6) | 1,37 (1,03 a 1,82) | 1,23 (0,92 a 1,65) | 0,417 | boa |
| Idade | 25 a 39 anos | 20.770 | 20.760 | 7,2 (6,3 a 8,2) | 6,5 (5,9 a 7,2) | 0,7 (-0,5 a 1,9) | 1,11 (0,93 a 1,31) | 1,00 (0,85 a 1,19) | 0,980 | boa |
| Idade | 40 a 59 anos | 20.440 | 20.430 | 9,8 (8,6 a 11,2) | 8,8 (8,0 a 9,6) | 1,1 (-0,4 a 2,6) | 1,12 (0,96 a 1,31) | 1,02 (0,87 a 1,20) | 0,912 | boa |
| Idade | 60 anos ou mais | 11.180 | 11.170 | 8,3 (7,0 a 9,7) | 9,9 (8,8 a 11,2) | -1,6 (-3,3 a 0,1) | 0,83 (0,69 a 1,01) | 0,78 (0,64 a 0,95) | 0,105 | boa |
| Sexo | Homem | 25.920 | 25.910 | 4,8 (4,0 a 5,7) | 4,6 (4,1 a 5,1) | 0,2 (-0,9 a 1,2) | 1,04 (0,83 a 1,29) | 1,07 (0,86 a 1,33) | 0,844 | boa |
| Sexo | Mulher | 34.280 | 34.270 | 10,4 (9,6 a 11,3) | 11,0 (10,2 a 11,8) | -0,5 (-1,7 a 0,6) | 0,95 (0,86 a 1,06) | 0,96 (0,86 a 1,06) | 0,715 | boa |
| Renda per capita | Até ¼ salário mínimo | 5.040 | 5.040 | 9,9 (7,7 a 12,7) | 10,4 (8,7 a 12,4) | -0,5 (-3,5 a 2,6) | 0,96 (0,71 a 1,29) | 0,87 (0,66 a 1,15) | 0,554 | boa |
| Renda per capita | Mais de ¼ até ½ salário mínimo | 9.200 | 9.200 | 10,6 (8,9 a 12,6) | 9,1 (7,9 a 10,4) | 1,5 (-0,7 a 3,7) | 1,17 (0,94 a 1,46) | 1,03 (0,82 a 1,28) | 0,912 | boa |
| Renda per capita | Mais de ½ até 1 salário mínimo | 17.510 | 17.510 | 9,6 (8,4 a 10,9) | 8,3 (7,5 a 9,2) | 1,3 (-0,2 a 2,8) | 1,15 (0,98 a 1,36) | 1,04 (0,88 a 1,22) | 0,897 | boa |
| Renda per capita | Mais de 1 até 2 salários mínimos | 15.500 | 15.500 | 8,3 (7,2 a 9,6) | 6,8 (6,0 a 7,7) | 1,5 (0,1 a 3,0) | 1,22 (1,01 a 1,48) | 1,07 (0,88 a 1,29) | 0,773 | boa |
| Renda per capita | Mais de 2 até 3 salários mínimos | 5.340 | 5.340 | 5,8 (4,2 a 7,9) | 6,5 (5,3 a 8,0) | -0,7 (-3,0 a 1,5) | 0,89 (0,61 a 1,30) | 0,78 (0,54 a 1,14) | 0,443 | cautela |
| Renda per capita | Mais de 3 até 5 salários mínimos | 3.850 | 3.850 | 4,4 (3,0 a 6,4) | 5,6 (4,3 a 7,2) | -1,2 (-3,4 a 1,0) | 0,79 (0,50 a 1,25) | 0,63 (0,41 a 0,97) | 0,208 | cautela |
| Renda per capita | Mais de 5 salários mínimos | 3.750 | 3.750 | 3,9 (2,6 a 5,7) | 4,8 (3,5 a 6,4) | -0,9 (-3,0 a 1,2) | 0,81 (0,50 a 1,32) | 0,68 (0,41 a 1,11) | 0,355 | cautela |
| Escolaridade | Sem instrução e fundamental incompleto | 24.080 | 24.080 | 10,7 (9,6 a 12,0) | 10,0 (9,2 a 10,8) | 0,7 (-0,7 a 2,1) | 1,07 (0,94 a 1,23) | 0,93 (0,81 a 1,07) | 0,538 | boa |
| Escolaridade | Fundamental completo e médio incompleto | 9.220 | 9.210 | 8,7 (7,3 a 10,4) | 7,2 (6,1 a 8,4) | 1,5 (-0,4 a 3,5) | 1,22 (0,96 a 1,54) | 1,04 (0,82 a 1,32) | 0,912 | boa |
| Escolaridade | Médio completo e superior incompleto | 19.150 | 19.140 | 6,7 (5,8 a 7,7) | 5,5 (4,9 a 6,2) | 1,1 (0,0 a 2,2) | 1,21 (1,01 a 1,44) | 1,05 (0,88 a 1,26) | 0,844 | boa |
| Escolaridade | Superior completo | 7.760 | 7.750 | 6,0 (4,5 a 8,0) | 5,5 (4,6 a 6,6) | 0,5 (-1,5 a 2,5) | 1,09 (0,78 a 1,54) | 0,95 (0,67 a 1,35) | 0,912 | boa |
| Cor ou raça | Branca | 24.110 | 24.100 | 7,5 (6,6 a 8,5) | 7,5 (6,8 a 8,1) | 0,0 (-1,1 a 1,1) | 1,00 (0,87 a 1,16) | 0,92 (0,79 a 1,06) | 0,486 | boa |
| Cor ou raça | Preta | 5.630 | 5.630 | 9,0 (7,3 a 11,1) | 8,3 (7,0 a 9,8) | 0,7 (-1,6 a 3,0) | 1,08 (0,83 a 1,40) | 0,97 (0,75 a 1,25) | 0,912 | boa |
| Cor ou raça | Amarela | 530 | 530 | 7,2 (3,8 a 13,1) | 8,0 (4,7 a 13,4) | -0,9 (-5,8 a 4,1) | 0,89 (0,46 a 1,72) | 0,93 (0,47 a 1,82) | 0,912 | imprecisa |
| Cor ou raça | Parda | 29.510 | 29.510 | 9,2 (8,2 a 10,2) | 7,6 (6,9 a 8,3) | 1,6 (0,5 a 2,7) | 1,21 (1,06 a 1,38) | 1,05 (0,92 a 1,20) | 0,773 | boa |
| Cor ou raça | Indígena | 420 | 420 | 7,7 (3,6 a 15,6) | 7,8 (3,7 a 15,5) | -0,1 (-8,0 a 7,8) | 0,99 (0,36 a 2,73) | 0,81 (0,30 a 2,21) | 0,897 | imprecisa |
| Região | Norte | 12.540 | 12.530 | 7,3 (6,2 a 8,6) | 5,1 (4,4 a 6,0) | 2,2 (0,8 a 3,5) | 1,42 (1,15 a 1,75) | 1,26 (1,03 a 1,56) | 0,185 | boa |
| Região | Nordeste | 18.300 | 18.300 | 8,5 (7,3 a 9,8) | 7,7 (7,0 a 8,5) | 0,8 (-0,6 a 2,1) | 1,10 (0,93 a 1,30) | 0,98 (0,83 a 1,17) | 0,913 | boa |
| Região | Sudeste | 14.290 | 14.290 | 8,3 (7,2 a 9,4) | 7,3 (6,5 a 8,2) | 1,0 (-0,3 a 2,3) | 1,14 (0,96 a 1,35) | 1,01 (0,85 a 1,19) | 0,967 | boa |
| Região | Sul | 7.550 | 7.540 | 9,3 (7,7 a 11,2) | 8,9 (7,8 a 10,2) | 0,4 (-1,7 a 2,5) | 1,05 (0,83 a 1,31) | 0,88 (0,71 a 1,10) | 0,486 | boa |
| Região | Centro-Oeste | 7.520 | 7.520 | 8,0 (6,9 a 9,2) | 8,3 (7,2 a 9,6) | -0,3 (-1,9 a 1,3) | 0,96 (0,79 a 1,17) | 0,84 (0,70 a 1,02) | 0,269 | boa |

### 2019

| Variável | Grupo | n | n no modelo | Frequentes (%) | Infrequentes (%) | Diferença (p.p.) | RP bruta | RP ajustada | q | Precisão |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idade | 18 a 24 anos | 8.140 | 8.140 | 10,0 (8,1 a 12,3) | 11,6 (10,1 a 13,2) | -1,5 (-4,2 a 1,1) | 0,87 (0,67 a 1,12) | 0,83 (0,65 a 1,06) | 0,386 | boa |
| Idade | 25 a 39 anos | 25.400 | 25.390 | 9,9 (8,8 a 11,1) | 9,5 (8,8 a 10,2) | 0,4 (-0,9 a 1,7) | 1,04 (0,91 a 1,19) | 0,95 (0,83 a 1,08) | 0,715 | boa |
| Idade | 40 a 59 anos | 32.260 | 32.240 | 12,4 (11,4 a 13,5) | 11,4 (10,7 a 12,1) | 1,0 (-0,3 a 2,3) | 1,09 (0,98 a 1,21) | 0,98 (0,88 a 1,09) | 0,908 | boa |
| Idade | 60 anos ou mais | 22.730 | 22.720 | 9,4 (8,4 a 10,5) | 11,6 (10,6 a 12,6) | -2,2 (-3,5 a -0,8) | 0,81 (0,71 a 0,93) | 0,72 (0,63 a 0,83) | < 0,001 | boa |
| Sexo | Homem | 41.660 | 41.650 | 5,5 (4,8 a 6,3) | 6,3 (5,8 a 6,9) | -0,8 (-1,7 a 0,0) | 0,87 (0,75 a 1,01) | 0,86 (0,74 a 1,01) | 0,237 | boa |
| Sexo | Mulher | 46.870 | 46.850 | 14,1 (13,2 a 15,1) | 15,7 (14,9 a 16,5) | -1,6 (-2,7 a -0,4) | 0,90 (0,83 a 0,97) | 0,89 (0,83 a 0,97) | 0,064 | boa |
| Renda per capita | Até ¼ salário mínimo | 9.060 | 9.060 | 16,4 (13,9 a 19,3) | 12,0 (10,7 a 13,3) | 4,5 (1,5 a 7,4) | 1,37 (1,13 a 1,67) | 1,16 (0,96 a 1,40) | 0,355 | boa |
| Renda per capita | Mais de ¼ até ½ salário mínimo | 13.480 | 13.480 | 12,9 (11,3 a 14,6) | 12,6 (11,4 a 14,0) | 0,2 (-1,8 a 2,3) | 1,02 (0,87 a 1,19) | 0,90 (0,77 a 1,05) | 0,443 | boa |
| Renda per capita | Mais de ½ até 1 salário mínimo | 25.760 | 25.760 | 11,5 (10,4 a 12,6) | 11,7 (10,9 a 12,6) | -0,2 (-1,6 a 1,1) | 0,98 (0,87 a 1,10) | 0,88 (0,78 a 0,98) | 0,185 | boa |
| Renda per capita | Mais de 1 até 2 salários mínimos | 22.160 | 22.160 | 9,2 (8,1 a 10,4) | 10,7 (9,9 a 11,7) | -1,5 (-2,9 a -0,1) | 0,86 (0,74 a 0,99) | 0,78 (0,67 a 0,90) | 0,011 | boa |
| Renda per capita | Mais de 2 até 3 salários mínimos | 7.520 | 7.510 | 9,1 (6,8 a 12,0) | 9,4 (8,1 a 10,8) | -0,3 (-3,2 a 2,6) | 0,97 (0,70 a 1,34) | 0,86 (0,64 a 1,14) | 0,538 | boa |
| Renda per capita | Mais de 3 até 5 salários mínimos | 5.490 | 5.490 | 7,7 (5,9 a 9,8) | 7,5 (6,2 a 9,2) | 0,1 (-2,2 a 2,4) | 1,01 (0,75 a 1,37) | 0,96 (0,72 a 1,30) | 0,912 | boa |
| Renda per capita | Mais de 5 salários mínimos | 5.050 | 5.050 | 8,7 (6,5 a 11,6) | 7,3 (6,0 a 9,0) | 1,4 (-1,6 a 4,4) | 1,19 (0,82 a 1,71) | 1,10 (0,76 a 1,57) | 0,874 | boa |
| Escolaridade | Sem instrução e fundamental incompleto | 35.570 | 35.560 | 13,3 (12,2 a 14,5) | 11,9 (11,2 a 12,7) | 1,3 (0,0 a 2,7) | 1,11 (1,00 a 1,23) | 0,94 (0,85 a 1,04) | 0,486 | boa |
| Escolaridade | Fundamental completo e médio incompleto | 12.000 | 12.000 | 12,0 (10,2 a 14,2) | 11,1 (10,0 a 12,4) | 0,9 (-1,4 a 3,2) | 1,08 (0,89 a 1,31) | 0,96 (0,79 a 1,16) | 0,897 | boa |
| Escolaridade | Médio completo e superior incompleto | 27.340 | 27.330 | 9,1 (8,2 a 10,0) | 10,4 (9,6 a 11,2) | -1,3 (-2,5 a -0,1) | 0,87 (0,77 a 0,99) | 0,81 (0,72 a 0,92) | 0,011 | boa |
| Escolaridade | Superior completo | 13.620 | 13.610 | 8,5 (7,0 a 10,3) | 9,3 (8,3 a 10,4) | -0,8 (-2,6 a 1,1) | 0,92 (0,74 a 1,14) | 0,84 (0,68 a 1,04) | 0,329 | boa |
| Cor ou raça | Branca | 32.410 | 32.400 | 10,0 (9,0 a 11,0) | 10,9 (10,2 a 11,7) | -0,9 (-2,1 a 0,2) | 0,91 (0,82 a 1,02) | 0,81 (0,73 a 0,91) | 0,004 | boa |
| Cor ou raça | Preta | 10.130 | 10.130 | 12,3 (10,7 a 14,1) | 11,4 (10,2 a 12,7) | 0,9 (-1,2 a 3,0) | 1,08 (0,90 a 1,29) | 1,00 (0,84 a 1,19) | 0,993 | boa |
| Cor ou raça | Amarela | 660 | 660 | 5,5 (2,5 a 11,7) | 10,3 (5,0 a 19,8) | -4,8 (-13,1 a 3,5) | 0,53 (0,19 a 1,50) | 0,44 (0,20 a 0,98) | 0,211 | imprecisa |
| Cor ou raça | Parda | 44.650 | 44.640 | 11,1 (10,3 a 12,0) | 10,7 (10,0 a 11,4) | 0,4 (-0,7 a 1,5) | 1,04 (0,94 a 1,15) | 0,93 (0,85 a 1,03) | 0,417 | boa |
| Cor ou raça | Indígena | 670 | 670 | 14,8 (8,0 a 25,8) | 11,0 (7,1 a 16,6) | 3,8 (-6,3 a 13,9) | 1,34 (0,64 a 2,83) | 0,97 (0,54 a 1,76) | 0,967 | cautela |
| Região | Norte | 16.940 | 16.930 | 8,2 (7,3 a 9,2) | 8,4 (7,5 a 9,3) | -0,2 (-1,4 a 1,0) | 0,97 (0,84 a 1,13) | 0,88 (0,76 a 1,02) | 0,281 | boa |
| Região | Nordeste | 30.700 | 30.690 | 11,1 (10,3 a 12,1) | 10,4 (9,8 a 11,1) | 0,7 (-0,4 a 1,8) | 1,07 (0,97 a 1,18) | 0,94 (0,85 a 1,04) | 0,451 | boa |
| Região | Sudeste | 19.440 | 19.430 | 11,3 (10,2 a 12,5) | 11,6 (10,8 a 12,6) | -0,4 (-1,8 a 1,0) | 0,97 (0,86 a 1,10) | 0,89 (0,79 a 1,00) | 0,211 | boa |
| Região | Sul | 11.280 | 11.270 | 9,9 (8,4 a 11,6) | 10,4 (9,4 a 11,4) | -0,5 (-2,2 a 1,2) | 0,95 (0,80 a 1,13) | 0,84 (0,71 a 1,00) | 0,214 | boa |
| Região | Centro-Oeste | 10.180 | 10.180 | 10,8 (9,4 a 12,4) | 11,7 (10,4 a 13,2) | -1,0 (-3,1 a 1,2) | 0,92 (0,76 a 1,11) | 0,83 (0,69 a 0,99) | 0,208 | boa |

## Em quais grupos aparece e em quais não

A classificação usa o valor de p, calculado antes de arredondar: p < 0,05 equivale a um intervalo que não inclui 1, mesmo quando o limite aparece escrito como 1,00. Um grupo com evidência de diferença e outro sem não prova que os dois são diferentes entre si; para isso existe o teste da seção seguinte.

**RP bruta, 2013**, 27 subgrupos:

- Menos sintomas entre os frequentes, e resiste à correção (q < 0,05): nenhum.
- Menos sintomas entre os frequentes, mas não resiste à correção: nenhum.
- Mais sintomas entre os frequentes, e resiste à correção: região, Norte: 1,42 (1,15 a 1,75).
- Mais sintomas entre os frequentes, mas não resiste à correção: idade, 18 a 24 anos: 1,37 (1,03 a 1,82); renda per capita, mais de 1 até 2 salários mínimos: 1,22 (1,01 a 1,48); escolaridade, médio completo e superior incompleto: 1,21 (1,01 a 1,44); cor ou raça, parda: 1,21 (1,06 a 1,38).
- Sem evidência estatística de diferença (o intervalo inclui 1): 22 subgrupos.
- Não estimável (uma das partes sem casos, ou desenho insuficiente): 0 subgrupos.

**RP bruta, 2019**, 27 subgrupos:

- Menos sintomas entre os frequentes, e resiste à correção (q < 0,05): idade, 60 anos ou mais: 0,81 (0,71 a 0,93).
- Menos sintomas entre os frequentes, mas não resiste à correção: sexo, mulher: 0,90 (0,83 a 0,97); renda per capita, mais de 1 até 2 salários mínimos: 0,86 (0,74 a 0,99); escolaridade, médio completo e superior incompleto: 0,87 (0,77 a 0,99).
- Mais sintomas entre os frequentes, e resiste à correção: renda per capita, até ¼ salário mínimo: 1,37 (1,13 a 1,67).
- Mais sintomas entre os frequentes, mas não resiste à correção: escolaridade, sem instrução e fundamental incompleto: 1,11 (1,00 a 1,23).
- Sem evidência estatística de diferença (o intervalo inclui 1): 21 subgrupos.
- Não estimável (uma das partes sem casos, ou desenho insuficiente): 0 subgrupos.

**RP ajustada, 2013**, 27 subgrupos:

- Menos sintomas entre os frequentes, e resiste à correção (q < 0,05): nenhum.
- Menos sintomas entre os frequentes, mas não resiste à correção: idade, 60 anos ou mais: 0,78 (0,64 a 0,95); renda per capita, mais de 3 até 5 salários mínimos: 0,63 (0,41 a 0,97).
- Mais sintomas entre os frequentes, e resiste à correção: nenhum.
- Mais sintomas entre os frequentes, mas não resiste à correção: região, Norte: 1,26 (1,03 a 1,56).
- Sem evidência estatística de diferença (o intervalo inclui 1): 24 subgrupos.
- Não estimável (uma das partes sem casos, ou desenho insuficiente): 0 subgrupos.

**RP ajustada, 2019**, 27 subgrupos:

- Menos sintomas entre os frequentes, e resiste à correção (q < 0,05): idade, 60 anos ou mais: 0,72 (0,63 a 0,83); renda per capita, mais de 1 até 2 salários mínimos: 0,78 (0,67 a 0,90); escolaridade, médio completo e superior incompleto: 0,81 (0,72 a 0,92); cor ou raça, branca: 0,81 (0,73 a 0,91).
- Menos sintomas entre os frequentes, mas não resiste à correção: sexo, mulher: 0,89 (0,83 a 0,97); renda per capita, mais de ½ até 1 salário mínimo: 0,88 (0,78 a 0,98); cor ou raça, amarela: 0,44 (0,20 a 0,98) [imprecisa]; região, Sudeste: 0,89 (0,79 a 1,00); região, Centro-Oeste: 0,83 (0,69 a 0,99).
- Mais sintomas entre os frequentes, e resiste à correção: nenhum.
- Mais sintomas entre os frequentes, mas não resiste à correção: nenhum.
- Sem evidência estatística de diferença (o intervalo inclui 1): 18 subgrupos.
- Não estimável (uma das partes sem casos, ou desenho insuficiente): 0 subgrupos.

## A associação muda com a idade?

Teste de Wald conjunto. Um p pequeno indica que a associação não é a mesma em todos os grupos; não diz em qual deles nem em que sentido. A idade era a pergunta do projeto; as outras variáveis são exploratórias e trazem também o q.

| Variável | Agrupamento | Ano | p, RP bruta | p, RP ajustada | p, Diferença em p.p. | p, PHQ-9 médio, ajustado |
| --- | --- | --- | --- | --- | --- | --- |
| Idade | Principal | 2013 | 0,019 | 0,008 | 0,027 | 0,008 |
| Sexo | Principal | 2013 | 0,485 (q 0,664) | 0,357 (q 0,570) | 0,365 (q 0,469) | 0,517 (q 0,575) |
| Renda per capita | Principal | 2013 | 0,287 (q 0,574) | 0,260 (q 0,520) | 0,169 (q 0,469) | 0,028 (q 0,053) |
| Escolaridade | Principal | 2013 | 0,682 (q 0,696) | 0,542 (q 0,602) | 0,861 (q 0,861) | 0,638 (q 0,638) |
| Cor ou raça | Principal | 2013 | 0,413 (q 0,664) | 0,399 (q 0,570) | 0,375 (q 0,469) | 0,032 (q 0,053) |
| Região | Principal | 2013 | 0,100 (q 0,333) | 0,139 (q 0,387) | 0,208 (q 0,469) | 0,045 (q 0,064) |
| Idade | Alternativo | 2013 | 0,007 | 0,002 | 0,010 | 0,001 |
| Idade | Complementar | 2013 | 0,002 | < 0,001 | 0,005 | < 0,001 |
| Idade | Principal | 2019 | 0,005 | 0,001 | 0,005 | 0,007 |
| Sexo | Principal | 2019 | 0,696 (q 0,696) | 0,857 (q 0,857) | 0,338 (q 0,469) | 0,245 (q 0,307) |
| Renda per capita | Principal | 2019 | 0,014 (q 0,071) | 0,007 (q 0,068) | 0,022 (q 0,109) | 0,003 (q 0,010) |
| Escolaridade | Principal | 2019 | 0,012 (q 0,071) | 0,154 (q 0,387) | 0,015 (q 0,109) | 0,003 (q 0,010) |
| Cor ou raça | Principal | 2019 | 0,239 (q 0,574) | 0,155 (q 0,387) | 0,266 (q 0,469) | < 0,001 (q 0,001) |
| Região | Principal | 2019 | 0,531 (q 0,664) | 0,510 (q 0,602) | 0,535 (q 0,595) | 0,019 (q 0,046) |
| Idade | Alternativo | 2019 | < 0,001 | < 0,001 | < 0,001 | < 0,001 |
| Idade | Complementar | 2019 | < 0,001 | < 0,001 | < 0,001 | < 0,001 |

O teste ajustado usa um modelo só para todas as idades: sexo, renda, escolaridade, cor ou raça e região têm o mesmo efeito em todas as faixas. As RP ajustadas de cada faixa, nas tabelas acima, vêm de um modelo por faixa. Comparadas diretamente essas quatro RP (conta acrescentada depois da revisão), o p da idade é: 2013, 0,043; 2019, 0,004.

## Outros agrupamentos da participação

RP de quem participa mais contra quem participa menos, em cada corte.

| Agrupamento | Ano | RP | Total | 18 a 24 anos | 25 a 39 anos | 40 a 59 anos | 60 anos ou mais |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Principal: pelo menos uma vez por semana | 2013 | bruta | 1,10 (1,00 a 1,21) | 1,37 (1,03 a 1,82) | 1,11 (0,93 a 1,31) | 1,12 (0,96 a 1,31) | 0,83 (0,69 a 1,01) |
| Principal: pelo menos uma vez por semana | 2013 | ajustada | 0,98 (0,89 a 1,08) | 1,23 (0,92 a 1,65) | 1,00 (0,85 a 1,19) | 1,02 (0,87 a 1,20) | 0,78 (0,64 a 0,95) |
| Principal: pelo menos uma vez por semana | 2019 | bruta | 0,99 (0,92 a 1,06) | 0,87 (0,67 a 1,12) | 1,04 (0,91 a 1,19) | 1,09 (0,98 a 1,21) | 0,81 (0,71 a 0,93) |
| Principal: pelo menos uma vez por semana | 2019 | ajustada | 0,89 (0,83 a 0,95) | 0,83 (0,65 a 1,06) | 0,95 (0,83 a 1,08) | 0,98 (0,88 a 1,09) | 0,72 (0,63 a 0,83) |
| Alternativo: pelo menos 2 a 3 vezes por mês | 2013 | bruta | 1,13 (1,03 a 1,24) | 1,41 (1,07 a 1,86) | 1,04 (0,88 a 1,22) | 1,22 (1,05 a 1,42) | 0,87 (0,72 a 1,04) |
| Alternativo: pelo menos 2 a 3 vezes por mês | 2013 | ajustada | 1,00 (0,91 a 1,10) | 1,26 (0,96 a 1,67) | 0,93 (0,79 a 1,10) | 1,10 (0,95 a 1,28) | 0,79 (0,66 a 0,95) |
| Alternativo: pelo menos 2 a 3 vezes por mês | 2019 | bruta | 1,00 (0,93 a 1,06) | 0,95 (0,74 a 1,23) | 1,07 (0,94 a 1,21) | 1,09 (0,98 a 1,21) | 0,77 (0,68 a 0,88) |
| Alternativo: pelo menos 2 a 3 vezes por mês | 2019 | ajustada | 0,89 (0,83 a 0,95) | 0,92 (0,71 a 1,17) | 0,96 (0,84 a 1,09) | 0,97 (0,87 a 1,08) | 0,68 (0,60 a 0,77) |
| Complementar: pelo menos uma vez no ano | 2013 | bruta | 1,12 (1,01 a 1,24) | 1,35 (1,00 a 1,82) | 1,23 (1,02 a 1,48) | 1,15 (0,97 a 1,35) | 0,78 (0,64 a 0,96) |
| Complementar: pelo menos uma vez no ano | 2013 | ajustada | 0,96 (0,87 a 1,06) | 1,20 (0,89 a 1,62) | 1,07 (0,89 a 1,29) | 1,00 (0,85 a 1,18) | 0,70 (0,57 a 0,85) |
| Complementar: pelo menos uma vez no ano | 2019 | bruta | 0,94 (0,87 a 1,01) | 0,83 (0,65 a 1,06) | 1,09 (0,95 a 1,25) | 1,06 (0,94 a 1,19) | 0,70 (0,61 a 0,80) |
| Complementar: pelo menos uma vez no ano | 2019 | ajustada | 0,85 (0,79 a 0,91) | 0,79 (0,62 a 1,00) | 0,99 (0,87 a 1,13) | 0,95 (0,84 a 1,07) | 0,62 (0,54 a 0,71) |

## As seis respostas originais

| Ano | Frequência | n | % das pessoas | Prevalência (%) | PHQ-9 médio | RP bruta | RP ajustada |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2013 | Mais de uma vez por semana | 9.540 | 15,2 | 9,5 (8,5 a 10,5) | 3,10 (2,94 a 3,26) | 1,30 (1,13 a 1,49) | 1,04 (0,91 a 1,19) |
| 2013 | Uma vez por semana | 12.950 | 21,6 | 7,6 (6,8 a 8,4) | 2,66 (2,53 a 2,79) | 1,04 (0,91 a 1,19) | 0,89 (0,78 a 1,03) |
| 2013 | De 2 a 3 vezes por mês | 6.480 | 11,0 | 8,5 (7,4 a 9,6) | 2,84 (2,67 a 3,02) | 1,16 (1,00 a 1,36) | 1,00 (0,86 a 1,17) |
| 2013 | Algumas vezes no ano | 10.940 | 18,7 | 7,6 (6,7 a 8,5) | 2,80 (2,67 a 2,94) | 1,04 (0,90 a 1,20) | 0,93 (0,81 a 1,08) |
| 2013 | Uma vez no ano | 2.270 | 3,5 | 7,6 (6,0 a 9,6) | 2,80 (2,50 a 3,10) | 1,05 (0,81 a 1,35) | 0,98 (0,77 a 1,26) |
| 2013 | Nenhuma vez | 18.020 | 29,9 | 7,3 (6,7 a 8,0) | 2,38 (2,27 a 2,49) | 1 (referência) | 1 (referência) |
| 2019 | Mais de uma vez por semana | 14.320 | 16,1 | 12,0 (11,0 a 13,0) | 3,69 (3,54 a 3,83) | 1,06 (0,96 a 1,17) | 0,89 (0,81 a 0,99) |
| 2019 | Uma vez por semana | 18.220 | 21,4 | 9,9 (9,1 a 10,7) | 3,24 (3,12 a 3,37) | 0,87 (0,79 a 0,96) | 0,77 (0,70 a 0,85) |
| 2019 | De 2 a 3 vezes por mês | 8.580 | 9,3 | 11,0 (9,7 a 12,3) | 3,48 (3,32 a 3,65) | 0,97 (0,85 a 1,11) | 0,87 (0,76 a 0,99) |
| 2019 | Algumas vezes no ano | 17.520 | 18,8 | 10,4 (9,6 a 11,2) | 3,45 (3,32 a 3,57) | 0,92 (0,84 a 1,01) | 0,88 (0,80 a 0,96) |
| 2019 | Uma vez no ano | 3.020 | 3,4 | 9,3 (7,7 a 11,1) | 3,23 (2,96 a 3,50) | 0,82 (0,68 a 0,99) | 0,83 (0,69 a 1,00) |
| 2019 | Nenhuma vez | 26.870 | 30,9 | 11,3 (10,7 a 12,0) | 3,40 (3,29 a 3,51) | 1 (referência) | 1 (referência) |

Teste conjunto de que as seis respostas têm a mesma prevalência, valor de p: 2013, bruto: 0,006; 2013, ajustado: 0,338; 2019, bruto: 0,004; 2019, ajustado: < 0,001.

## PHQ-9 como pontuação (0 a 27)

Diferença de médias, frequentes menos infrequentes, em pontos. Negativa: menos sintomas entre os frequentes.

| Ano | Variável | Grupo | Média, frequentes | Média, infrequentes | Diferença bruta | Diferença ajustada | q (ajustada) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2013 | Total | Todos | 2,84 | 2,61 | 0,23 (0,11 a 0,35) | 0,05 (-0,07 a 0,17) | – |
| 2013 | Idade | 18 a 24 anos | 2,50 | 2,18 | 0,32 (0,02 a 0,62) | 0,22 (-0,09 a 0,52) | 0,436 |
| 2013 | Idade | 25 a 39 anos | 2,62 | 2,34 | 0,28 (0,10 a 0,47) | 0,16 (-0,02 a 0,34) | 0,241 |
| 2013 | Idade | 40 a 59 anos | 3,11 | 2,86 | 0,25 (0,02 a 0,48) | 0,09 (-0,15 a 0,32) | 0,780 |
| 2013 | Idade | 60 anos ou mais | 2,91 | 3,07 | -0,17 (-0,44 a 0,11) | -0,34 (-0,62 a -0,06) | 0,090 |
| 2013 | Sexo | Homem | 1,97 | 1,95 | 0,02 (-0,15 a 0,19) | 0,08 (-0,09 a 0,25) | 0,656 |
| 2013 | Sexo | Mulher | 3,35 | 3,36 | -0,01 (-0,18 a 0,16) | 0,02 (-0,14 a 0,19) | 0,949 |
| 2013 | Renda per capita | Até ¼ salário mínimo | 3,27 | 3,10 | 0,17 (-0,32 a 0,66) | -0,01 (-0,45 a 0,44) | 0,992 |
| 2013 | Renda per capita | Mais de ¼ até ½ salário mínimo | 3,33 | 2,90 | 0,43 (0,07 a 0,79) | 0,24 (-0,12 a 0,60) | 0,437 |
| 2013 | Renda per capita | Mais de ½ até 1 salário mínimo | 3,18 | 2,80 | 0,38 (0,17 a 0,60) | 0,19 (-0,02 a 0,41) | 0,241 |
| 2013 | Renda per capita | Mais de 1 até 2 salários mínimos | 2,71 | 2,43 | 0,28 (0,05 a 0,52) | 0,07 (-0,16 a 0,31) | 0,798 |
| 2013 | Renda per capita | Mais de 2 até 3 salários mínimos | 2,22 | 2,31 | -0,10 (-0,46 a 0,26) | -0,24 (-0,60 a 0,11) | 0,437 |
| 2013 | Renda per capita | Mais de 3 até 5 salários mínimos | 2,11 | 2,24 | -0,13 (-0,51 a 0,25) | -0,41 (-0,77 a -0,04) | 0,122 |
| 2013 | Renda per capita | Mais de 5 salários mínimos | 2,13 | 2,12 | 0,01 (-0,40 a 0,42) | -0,13 (-0,57 a 0,30) | 0,798 |
| 2013 | Escolaridade | Sem instrução e fundamental incompleto | 3,40 | 3,07 | 0,32 (0,12 a 0,53) | 0,03 (-0,17 a 0,24) | 0,948 |
| 2013 | Escolaridade | Fundamental completo e médio incompleto | 2,86 | 2,49 | 0,37 (0,05 a 0,70) | 0,14 (-0,19 a 0,47) | 0,760 |
| 2013 | Escolaridade | Médio completo e superior incompleto | 2,46 | 2,21 | 0,25 (0,07 a 0,42) | 0,05 (-0,13 a 0,22) | 0,842 |
| 2013 | Escolaridade | Superior completo | 2,35 | 2,26 | 0,09 (-0,23 a 0,41) | -0,05 (-0,37 a 0,26) | 0,944 |
| 2013 | Cor ou raça | Branca | 2,67 | 2,59 | 0,07 (-0,10 a 0,25) | -0,06 (-0,24 a 0,11) | 0,780 |
| 2013 | Cor ou raça | Preta | 2,83 | 2,69 | 0,15 (-0,21 a 0,50) | -0,10 (-0,45 a 0,25) | 0,838 |
| 2013 | Cor ou raça | Amarela | 2,49 | 2,70 | -0,21 (-1,14 a 0,71) | -0,22 (-1,20 a 0,76) | 0,863 |
| 2013 | Cor ou raça | Parda | 3,04 | 2,61 | 0,43 (0,26 a 0,60) | 0,20 (0,03 a 0,37) | 0,090 |
| 2013 | Cor ou raça | Indígena | 3,61 | 3,30 | 0,31 (-1,13 a 1,76) | -0,01 (-1,28 a 1,26) | 0,992 |
| 2013 | Região | Norte | 2,74 | 2,15 | 0,59 (0,35 a 0,83) | 0,41 (0,17 a 0,64) | 0,008 |
| 2013 | Região | Nordeste | 3,16 | 2,75 | 0,41 (0,20 a 0,63) | 0,20 (-0,02 a 0,42) | 0,241 |
| 2013 | Região | Sudeste | 2,59 | 2,42 | 0,18 (-0,03 a 0,38) | -0,02 (-0,22 a 0,18) | 0,960 |
| 2013 | Região | Sul | 3,18 | 3,02 | 0,16 (-0,12 a 0,44) | -0,12 (-0,41 a 0,18) | 0,780 |
| 2013 | Região | Centro-Oeste | 2,96 | 2,73 | 0,23 (0,00 a 0,47) | -0,03 (-0,26 a 0,20) | 0,949 |
| 2019 | Total | Todos | 3,43 | 3,42 | 0,02 (-0,10 a 0,13) | -0,22 (-0,33 a -0,11) | – |
| 2019 | Idade | 18 a 24 anos | 3,28 | 3,39 | -0,11 (-0,51 a 0,29) | -0,22 (-0,61 a 0,17) | 0,564 |
| 2019 | Idade | 25 a 39 anos | 3,23 | 3,23 | 0,00 (-0,21 a 0,22) | -0,19 (-0,40 a 0,01) | 0,241 |
| 2019 | Idade | 40 a 59 anos | 3,68 | 3,51 | 0,17 (-0,01 a 0,36) | -0,07 (-0,25 a 0,12) | 0,780 |
| 2019 | Idade | 60 anos ou mais | 3,33 | 3,56 | -0,23 (-0,44 a -0,01) | -0,49 (-0,70 a -0,28) | < 0,001 |
| 2019 | Sexo | Homem | 2,29 | 2,46 | -0,17 (-0,31 a -0,03) | -0,17 (-0,31 a -0,03) | 0,090 |
| 2019 | Sexo | Mulher | 4,17 | 4,44 | -0,27 (-0,45 a -0,09) | -0,28 (-0,46 a -0,10) | 0,014 |
| 2019 | Renda per capita | Até ¼ salário mínimo | 4,40 | 3,71 | 0,69 (0,27 a 1,10) | 0,27 (-0,12 a 0,65) | 0,437 |
| 2019 | Renda per capita | Mais de ¼ até ½ salário mínimo | 3,88 | 3,74 | 0,14 (-0,17 a 0,46) | -0,16 (-0,47 a 0,16) | 0,656 |
| 2019 | Renda per capita | Mais de ½ até 1 salário mínimo | 3,64 | 3,55 | 0,09 (-0,13 a 0,30) | -0,19 (-0,40 a 0,02) | 0,241 |
| 2019 | Renda per capita | Mais de 1 até 2 salários mínimos | 3,10 | 3,35 | -0,25 (-0,46 a -0,04) | -0,47 (-0,68 a -0,26) | < 0,001 |
| 2019 | Renda per capita | Mais de 2 até 3 salários mínimos | 3,06 | 3,13 | -0,07 (-0,54 a 0,40) | -0,32 (-0,75 a 0,11) | 0,411 |
| 2019 | Renda per capita | Mais de 3 até 5 salários mínimos | 2,78 | 2,86 | -0,09 (-0,44 a 0,27) | -0,19 (-0,55 a 0,17) | 0,615 |
| 2019 | Renda per capita | Mais de 5 salários mínimos | 3,07 | 2,90 | 0,17 (-0,29 a 0,64) | 0,05 (-0,39 a 0,49) | 0,960 |
| 2019 | Escolaridade | Sem instrução e fundamental incompleto | 4,03 | 3,64 | 0,39 (0,19 a 0,60) | -0,05 (-0,24 a 0,14) | 0,842 |
| 2019 | Escolaridade | Fundamental completo e médio incompleto | 3,51 | 3,37 | 0,14 (-0,22 a 0,50) | -0,13 (-0,47 a 0,22) | 0,780 |
| 2019 | Escolaridade | Médio completo e superior incompleto | 3,07 | 3,29 | -0,22 (-0,41 a -0,03) | -0,39 (-0,57 a -0,20) | < 0,001 |
| 2019 | Escolaridade | Superior completo | 2,99 | 3,22 | -0,22 (-0,49 a 0,05) | -0,40 (-0,66 a -0,13) | 0,021 |
| 2019 | Cor ou raça | Branca | 3,20 | 3,47 | -0,27 (-0,44 a -0,10) | -0,54 (-0,70 a -0,37) | < 0,001 |
| 2019 | Cor ou raça | Preta | 3,79 | 3,60 | 0,19 (-0,15 a 0,53) | 0,01 (-0,33 a 0,34) | 0,992 |
| 2019 | Cor ou raça | Amarela | 2,98 | 2,90 | 0,07 (-1,06 a 1,20) | 0,01 (-0,89 a 0,92) | 0,992 |
| 2019 | Cor ou raça | Parda | 3,56 | 3,33 | 0,22 (0,05 a 0,39) | 0,00 (-0,17 a 0,17) | 0,992 |
| 2019 | Cor ou raça | Indígena | 4,14 | 3,16 | 0,99 (-0,50 a 2,47) | 0,02 (-1,30 a 1,34) | 0,992 |
| 2019 | Região | Norte | 3,10 | 2,95 | 0,15 (-0,05 a 0,35) | -0,01 (-0,22 a 0,19) | 0,992 |
| 2019 | Região | Nordeste | 3,66 | 3,41 | 0,25 (0,09 a 0,41) | -0,06 (-0,22 a 0,11) | 0,785 |
| 2019 | Região | Sudeste | 3,43 | 3,53 | -0,10 (-0,31 a 0,11) | -0,32 (-0,52 a -0,12) | 0,014 |
| 2019 | Região | Sul | 3,17 | 3,30 | -0,13 (-0,39 a 0,13) | -0,42 (-0,68 a -0,17) | 0,012 |
| 2019 | Região | Centro-Oeste | 3,53 | 3,49 | 0,05 (-0,29 a 0,38) | -0,21 (-0,54 a 0,11) | 0,437 |

## Sensibilidade

| Ano | Mudança | RP | Total | 18 a 24 anos | 25 a 39 anos | 40 a 59 anos | 60 anos ou mais |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2013 | Resultado principal | bruta | 1,10 (1,00 a 1,21) | 1,37 (1,03 a 1,82) | 1,11 (0,93 a 1,31) | 1,12 (0,96 a 1,31) | 0,83 (0,69 a 1,01) |
| 2013 | Resultado principal | ajustada | 0,98 (0,89 a 1,08) | 1,23 (0,92 a 1,65) | 1,00 (0,85 a 1,19) | 1,02 (0,87 a 1,20) | 0,78 (0,64 a 0,95) |
| 2013 | Só respostas da própria pessoa | bruta | 1,12 (1,02 a 1,24) | omitida | omitida | omitida | omitida |
| 2013 | Só respostas da própria pessoa | ajustada | 1,00 (0,90 a 1,10) | omitida | omitida | omitida | omitida |
| 2013 | Ajuste com idade em anos (e ao quadrado) e escolaridade em sete níveis | ajustada | 0,98 (0,89 a 1,08) | 1,22 (0,91 a 1,64) | 0,99 (0,84 a 1,17) | 1,02 (0,87 a 1,20) | 0,81 (0,67 a 0,99) |
| 2013 | Erro-padrão sem a pós-estratificação | bruta | 1,10 (1,00 a 1,21) | 1,37 (1,02 a 1,83) | 1,11 (0,93 a 1,31) | 1,12 (0,96 a 1,32) | 0,83 (0,69 a 1,01) |
| 2013 | Erro-padrão sem a pós-estratificação | ajustada | 0,98 (0,89 a 1,08) | 1,23 (0,91 a 1,66) | 1,00 (0,85 a 1,19) | 1,02 (0,87 a 1,20) | 0,78 (0,64 a 0,95) |
| 2019 | Resultado principal | bruta | 0,99 (0,92 a 1,06) | 0,87 (0,67 a 1,12) | 1,04 (0,91 a 1,19) | 1,09 (0,98 a 1,21) | 0,81 (0,71 a 0,93) |
| 2019 | Resultado principal | ajustada | 0,89 (0,83 a 0,95) | 0,83 (0,65 a 1,06) | 0,95 (0,83 a 1,08) | 0,98 (0,88 a 1,09) | 0,72 (0,63 a 0,83) |
| 2019 | Só respostas da própria pessoa | bruta | 1,02 (0,95 a 1,10) | 0,90 (0,69 a 1,16) | 1,06 (0,92 a 1,21) | 1,11 (0,99 a 1,23) | 0,89 (0,77 a 1,03) |
| 2019 | Só respostas da própria pessoa | ajustada | 0,91 (0,85 a 0,98) | 0,86 (0,67 a 1,10) | 0,96 (0,84 a 1,10) | 0,99 (0,89 a 1,10) | 0,77 (0,67 a 0,89) |
| 2019 | Ajuste com idade em anos (e ao quadrado) e escolaridade em sete níveis | ajustada | 0,90 (0,84 a 0,96) | 0,84 (0,66 a 1,07) | 0,95 (0,83 a 1,09) | 0,98 (0,88 a 1,09) | 0,74 (0,65 a 0,85) |
| 2019 | Erro-padrão sem a pós-estratificação | bruta | 0,99 (0,92 a 1,06) | 0,87 (0,67 a 1,13) | 1,04 (0,91 a 1,20) | 1,09 (0,98 a 1,21) | 0,81 (0,71 a 0,93) |
| 2019 | Erro-padrão sem a pós-estratificação | ajustada | 0,89 (0,83 a 0,95) | 0,83 (0,65 a 1,07) | 0,95 (0,83 a 1,09) | 0,98 (0,88 a 1,09) | 0,72 (0,63 a 0,83) |

Omitida: a diferença para o resultado principal isolaria menos de 10 pessoas. Pelo mesmo motivo, a repetição sem a entrevista de maior peso só aparece na síntese.

Valor de p da interação com a idade (RP ajustada): 2013, resultado principal: 0,008; 2013, só respostas da própria pessoa: 0,010; 2013, erro-padrão sem a pós-estratificação: 0,009; 2019, resultado principal: 0,001; 2019, só respostas da própria pessoa: 0,031; 2019, erro-padrão sem a pós-estratificação: 0,002.

**Síntese**, com os dois anos juntos. A maior mudança é a distância entre a RP da repetição e a do resultado principal. A última coluna conta as RP em que o p passa de um lado para o outro de 0,05.

| Mudança | Grupos | RP | RP comparadas | Maior mudança | Cruzam 0,05 |
| --- | --- | --- | --- | --- | --- |
| Só respostas da própria pessoa | total e faixas etárias | bruta | 10 | 0,08 | 1 |
| Só respostas da própria pessoa | total e faixas etárias | ajustada | 10 | 0,05 | 0 |
| Só respostas da própria pessoa | outros subgrupos | bruta | 46 | 0,50 | 3 |
| Só respostas da própria pessoa | outros subgrupos | ajustada | 46 | 0,54 | 2 |
| Ajuste com idade em anos (e ao quadrado) e escolaridade em sete níveis | total e faixas etárias | ajustada | 10 | 0,03 | 0 |
| Ajuste com idade em anos (e ao quadrado) e escolaridade em sete níveis | outros subgrupos | ajustada | 46 | 0,40 | 2 |
| Erro-padrão sem a pós-estratificação | total e faixas etárias | bruta | 10 | 0,00 | 1 |
| Erro-padrão sem a pós-estratificação | total e faixas etárias | ajustada | 10 | 0,00 | 0 |
| Erro-padrão sem a pós-estratificação | outros subgrupos | bruta | 46 | 0,00 | 0 |
| Erro-padrão sem a pós-estratificação | outros subgrupos | ajustada | 46 | 0,00 | 1 |
| Sem a entrevista de maior peso do ano | total e faixas etárias | bruta | 10 | 0,01 | 1 |
| Sem a entrevista de maior peso do ano | total e faixas etárias | ajustada | 10 | 0,01 | 0 |
| Sem a entrevista de maior peso do ano | outros subgrupos | bruta | 46 | 0,00 | 0 |
| Sem a entrevista de maior peso do ano | outros subgrupos | ajustada | 46 | 0,00 | 0 |

## Comparação com os resultados publicados

O corte, pelo menos 2 a 3 vezes por mês, foi inferido pelo projeto: os artigos não informam quais respostas entram em cada grupo, e este reproduz a distribuição que eles publicaram. "Infrequente" é quem fica abaixo do corte. A RP desta tabela é infrequente dividido por frequente, como no artigo dos idosos. O n é o do grupo, antes do ajuste: a RP ajustada usa algumas pessoas a menos.

| Estudo | Medida | Sexo | Participação | n do grupo | Publicado | Projeto | IC simétrico do projeto | Valor igual? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jovens, 2013 | Prevalência (%) | Todos | total | 7.823 | 5,6 (4,8 a 6,4) | 5,6 (4,9 a 6,5) | 4,8 a 6,4 | sim |
| Jovens, 2013 | Prevalência (%) | Todos | frequente | 3.407 | 6,8 (5,8 a 8,1) | 6,8 (5,5 a 8,2) | 5,4 a 8,1 | sim |
| Jovens, 2013 | Prevalência (%) | Todos | infrequente | 4.416 | 4,8 (3,8 a 5,4) | 4,8 (3,9 a 5,8) | 3,8 a 5,7 | sim |
| Jovens, 2013 | Prevalência (%) | Homem | total | 3.467 | 2,9 (2,0 a 3,8) | 2,9 (2,2 a 3,9) | 2,0 a 3,8 | sim |
| Jovens, 2013 | Prevalência (%) | Homem | frequente | 1.262 | 3,5 (1,7 a 5,3) | 3,5 (2,1 a 5,8) | 1,7 a 5,3 | sim |
| Jovens, 2013 | Prevalência (%) | Homem | infrequente | 2.205 | 2,6 (1,7 a 3,5) | 2,6 (1,9 a 3,6) | 1,7 a 3,5 | sim |
| Jovens, 2013 | Prevalência (%) | Mulher | total | 4.356 | 8,3 (6,9 a 9,6) | 8,3 (7,1 a 9,6) | 7,0 a 9,5 | sim |
| Jovens, 2013 | Prevalência (%) | Mulher | frequente | 2.145 | 9,0 (7,1 a 11,0) | 9,0 (7,3 a 11,1) | 7,1 a 11,0 | sim |
| Jovens, 2013 | Prevalência (%) | Mulher | infrequente | 2.211 | 7,5 (5,7 a 9,3) | 7,5 (5,9 a 9,5) | 5,7 a 9,3 | sim |
| Idosos, 2019 | Prevalência (%) | Todos | total | 22.728 | 10,7 (9,9 a 11,5) | 10,7 (10,0 a 11,5) | 10,0 a 11,5 | sim |
| Idosos, 2019 | Prevalência (%) | Todos | frequente | 10.892 | 9,3 (8,4 a 10,3) | 9,3 (8,4 a 10,3) | 8,4 a 10,3 | sim |
| Idosos, 2019 | Prevalência (%) | Todos | infrequente | 11.836 | 12,0 (11,0 a 13,2) | 12,0 (11,0 a 13,2) | 11,0 a 13,1 | sim |
| Idosos, 2019 | Prevalência (%) | Homem | total | 10.193 | 6,6 (5,7 a 7,5) | 6,6 (5,7 a 7,5) | 5,7 a 7,5 | sim |
| Idosos, 2019 | Prevalência (%) | Mulher | total | 12.535 | 13,9 (12,9 a 15,0) | 13,9 (12,9 a 15,0) | 12,8 a 15,0 | sim |
| Idosos, 2019 | RP bruta | Todos | infrequente / frequente | 22.728 | 1,29 (1,13 a 1,47) | 1,29 (1,13 a 1,47) | – | sim |
| Idosos, 2019 | RP ajustada | Todos | infrequente / frequente | 22.728 | 1,20 (1,07 a 1,35) | 1,47 (1,30 a 1,67) | – | **não** |
| Jovens, 2019 | Prevalência (%) | Todos | total | 8.047 | 10,9 (9,6 a 12,2) | 10,9 (9,7 a 12,2) | 9,6 a 12,1 | sim |
| Jovens, 2019 | Prevalência (%) | Todos | frequente | 3.159 | 10,8 (8,5 a 13,1) | 10,8 (8,8 a 13,2) | 8,6 a 13,0 | sim |
| Jovens, 2019 | Prevalência (%) | Todos | infrequente | 4.888 | 10,9 (9,3 a 12,6) | 10,9 (9,5 a 12,6) | 9,4 a 12,5 | sim |
| Jovens, 2019 | Prevalência (%) | Homem | total | 3.800 | 6,2 (4,7 a 7,7) | 6,2 (4,9 a 7,9) | 4,7 a 7,8 | sim |
| Jovens, 2019 | Prevalência (%) | Homem | frequente | 1.305 | 6,6 (3,5 a 9,7) | 6,6 (4,2 a 10,3) | 3,6 a 9,6 | sim |
| Jovens, 2019 | Prevalência (%) | Homem | infrequente | 2.495 | 6,0 (4,3 a 7,8) | 6,0 (4,5 a 8,0) | 4,3 a 7,8 | sim |
| Jovens, 2019 | Prevalência (%) | Mulher | total | 4.247 | 15,6 (13,5 a 17,6) | 15,6 (13,7 a 17,6) | 13,6 a 17,5 | sim |
| Jovens, 2019 | Prevalência (%) | Mulher | frequente | 1.854 | 14,3 (11,1 a 17,5) | 14,3 (11,4 a 17,7) | 11,1 a 17,4 | sim |
| Jovens, 2019 | Prevalência (%) | Mulher | infrequente | 2.393 | 16,5 (13,8 a 19,3) | 16,5 (14,0 a 19,4) | 13,9 a 19,2 | sim |

Estimativas pontuais iguais, depois de arredondar: 24 de 25. O intervalo de confiança também é idêntico em 5. O motivo da diferença está em `docs/analise.md`.

**Jovens: o filtro muda de um ano para o outro.** Para chegar aos n publicados é preciso incluir todas as respostas em 2013 e, em 2019, só as da própria pessoa. A tabela mostra as prevalências (%) com os dois filtros. Não sabemos se a diferença foi intencional: é uma incerteza do método ao comparar os anos.

| Ano | Participação | Todas as respostas | Só da própria pessoa |
| --- | --- | --- | --- |
| 2013 | total | 5,6 (4,9 a 6,5), n = 7.823 (o do artigo) | 5,5 (4,8 a 6,4), n = 7.774 |
| 2013 | frequente | 6,8 (5,5 a 8,2), n = 3.407 (o do artigo) | 6,8 (5,6 a 8,3), n = 3.390 |
| 2013 | infrequente | 4,8 (3,9 a 5,8), n = 4.416 (o do artigo) | 4,6 (3,8 a 5,6), n = 4.384 |
| 2019 | total | 11,1 (9,9 a 12,4), n = 8.145 | 10,9 (9,7 a 12,2), n = 8.047 (o do artigo) |
| 2019 | frequente | 10,8 (8,8 a 13,2), n = 3.200 | 10,8 (8,8 a 13,2), n = 3.159 (o do artigo) |
| 2019 | infrequente | 11,3 (9,8 a 13,0), n = 4.945 | 10,9 (9,5 a 12,6), n = 4.888 (o do artigo) |

## Quantas comparações foram feitas

Ao todo, são 1.972 valores de p: 1.090 de associações na análise principal, 672 nas repetições de sensibilidade e 210 testes conjuntos. Ficam fora dessa conta os da repetição sem a entrevista de maior peso, que só tem síntese. Muitos repetem a mesma comparação de outro jeito, então não são independentes. A tabela conta os subgrupos, nos dois anos juntos: "a menos" é menos sintomas entre quem participa mais.

A coluna dos esperados por acaso é 5% dos testes. É a média que se teria se **nenhum** subgrupo tivesse diferença de verdade (todas as hipóteses nulas verdadeiras). Não é uma estimativa de quantos dos resultados encontrados são falsos.

| Agrupamento | Medida | Testes | Não estimáveis | p < 0,05 esperados se não houvesse diferença alguma | p < 0,05, a menos | p < 0,05, a mais | q < 0,05, a menos | q < 0,05, a mais |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Principal: pelo menos uma vez por semana | Diferença em p.p. | 54 | 0 | 2,7 | 4 | 7 | 0 | 0 |
| Principal: pelo menos uma vez por semana | RP bruta | 54 | 0 | 2,7 | 4 | 7 | 1 | 2 |
| Principal: pelo menos uma vez por semana | RP ajustada | 54 | 0 | 2,7 | 11 | 1 | 4 | 0 |
| Principal: pelo menos uma vez por semana | PHQ-9 médio, bruto | 54 | 0 | 2,7 | 6 | 16 | 2 | 11 |
| Principal: pelo menos uma vez por semana | PHQ-9 médio, ajustado | 54 | 0 | 2,7 | 11 | 2 | 8 | 1 |
| Alternativo: pelo menos 2 a 3 vezes por mês | Diferença em p.p. | 54 | 0 | 2,7 | 2 | 8 | 1 | 0 |
| Alternativo: pelo menos 2 a 3 vezes por mês | RP bruta | 54 | 0 | 2,7 | 2 | 9 | 1 | 0 |
| Alternativo: pelo menos 2 a 3 vezes por mês | RP ajustada | 54 | 0 | 2,7 | 11 | 0 | 7 | 0 |
| Alternativo: pelo menos 2 a 3 vezes por mês | PHQ-9 médio, bruto | 54 | 0 | 2,7 | 4 | 20 | 3 | 17 |
| Alternativo: pelo menos 2 a 3 vezes por mês | PHQ-9 médio, ajustado | 54 | 0 | 2,7 | 12 | 2 | 10 | 1 |
| Complementar: pelo menos uma vez no ano | Diferença em p.p. | 54 | 0 | 2,7 | 8 | 4 | 2 | 0 |
| Complementar: pelo menos uma vez no ano | RP bruta | 54 | 0 | 2,7 | 10 | 3 | 3 | 0 |
| Complementar: pelo menos uma vez no ano | RP ajustada | 54 | 0 | 2,7 | 19 | 0 | 14 | 0 |
| Complementar: pelo menos uma vez no ano | PHQ-9 médio, bruto | 54 | 0 | 2,7 | 3 | 27 | 3 | 23 |
| Complementar: pelo menos uma vez no ano | PHQ-9 médio, ajustado | 54 | 0 | 2,7 | 10 | 10 | 6 | 5 |
| Seis respostas contra nenhuma vez | Diferença em p.p. | 40 | 0 | 2,0 | 6 | 7 | 5 | 0 |
| Seis respostas contra nenhuma vez | RP bruta | 40 | 0 | 2,0 | 5 | 7 | 5 | 1 |
| Seis respostas contra nenhuma vez | RP ajustada | 40 | 0 | 2,0 | 9 | 0 | 6 | 0 |
| Seis respostas contra nenhuma vez | PHQ-9 médio, bruto | 40 | 0 | 2,0 | 4 | 14 | 3 | 11 |
| Seis respostas contra nenhuma vez | PHQ-9 médio, ajustado | 40 | 0 | 2,0 | 8 | 8 | 6 | 5 |

## Estimativas sem intervalo de confiança

Com uma UPA só em cada estrato do grupo, não sobram graus de liberdade para medir a incerteza. A estimativa fica na tabela, marcada como imprecisa, e não deve ser usada.

| Ano | Agrupamento | Participação | Variável | Grupo | n | Prevalência (%) | Motivo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2013 | Seis respostas | Uma vez no ano | Cor ou raça | Indígena | 10 | 16,6 | uma UPA por estrato (zero graus de liberdade) |
