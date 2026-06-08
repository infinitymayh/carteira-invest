# Roteiro do vídeo metodológico (3 a 5 minutos)

## 0:00 a 0:25 - Abertura

Olá, somos  Vinícius Antiques Barbosa, Gustavo Arbex, Giovane Oliveira, Raquel Xavier Lopes, Maria Cecília Azevedo Pinho, Marcelo Tesch Cassiani, Lucas Pavan Martinez, Mayara Soares Santos. Neste vídeo vamos explicar a
metodologia usada para construir uma carteira otimizada e comparar seu
desempenho com o CDI.

## 0:25 a 1:15 - Dados e ativos

Usamos preços ajustados diários do Yahoo Finance entre janeiro de 2020 e
dezembro de 2025. Escolhemos cinco ETFs da B3. O BOVA11 representa as grandes
ações brasileiras; o SMAL11 adiciona empresas menores; o DIVO11 busca empresas
pagadoras de dividendos; o IVVB11 oferece exposição às ações americanas e ao
dólar; e o GOLD11 adiciona ouro como proteção.

Para o benchmark, usamos a série diária do CDI, código 12 do Banco Central.
Escolhemos dados diários porque eles fornecem mais observações para estimar
retornos, volatilidades e correlações.

## 1:15 a 2:15 - Treino, teste e otimização

Separamos os dados de 2020 a 2024 para treino e reservamos todo o ano de 2025
para teste. Essa separação é importante porque os pesos são definidos sem
conhecer os retornos do período de avaliação.

A técnica adotada foi a maximização da razão de Sharpe em relação ao CDI. Em
termos simples, o algoritmo procura a combinação com maior retorno acima do CDI
por unidade de risco. Não permitimos pesos negativos, a soma dos pesos precisa
ser 100%, cada ETF recebe pelo menos 5% e nenhum pode passar de 40%. Essas
regras preservam a diversificação e reduzem concentração.

## 2:15 a 3:35 - Resultados

Na tela, apresentar `resultados/pesos.csv` e ler os pesos:

- BOVA11: **5,00%**
- SMAL11: **5,00%**
- DIVO11: **10,00%**
- IVVB11: **40,00%**
- GOLD11: **40,00%**

No teste de 2025, a carteira teve retorno acumulado de **26,43%**, retorno
anualizado de **26,67%**, volatilidade de **10,79%** e drawdown máximo de
**-4,69%**. No mesmo período, o CDI rendeu **14,32% ao ano**. Assim, a carteira
entregou **186,24% do CDI**.

Mostrar o gráfico `resultados/carteira_vs_cdi.png` e comentar os momentos em
que a carteira ficou acima ou abaixo do CDI. Depois, mostrar o gráfico de
correlações para reforçar o efeito da diversificação.

## 3:35 a 4:10 - Conclusão

A estratégia aplica uma técnica objetiva e avalia o resultado fora da amostra.
Porém, ela depende dos retornos históricos e não prevê crises ou mudanças
estruturais. Por isso, os resultados devem ser interpretados como um estudo
acadêmico, e não como garantia de retorno futuro. Obrigado.
