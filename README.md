# Carteira de investimentos otimizada

Trabalho da disciplina **EAD0830 - IA e ML Aplicados a Finanças**. O programa
constrói uma carteira diversificada de ETFs, define os pesos usando otimização
e compara o resultado fora da amostra com o CDI.

Vinícius Antiques Barbosa - 13731215

Gustavo Arbex - 14576663

Giovane Oliveira - 14614244

Raquel Xavier Lopes - 14605320

Maria Cecília Azevedo Pinho - 14708843

Marcelo Tesch Cassiani - 14778348

Lucas Pavan Martinez - 14591476

Mayara Soares Santos - 14675948

## Escolha dos ativos

Foram escolhidos ETFs porque eles já possuem diversificação interna, são
negociados na B3 e seus preços podem ser obtidos de forma pública.

| Ativo | Papel na carteira |
|---|---|
| BOVA11 | Representa as maiores ações brasileiras e serve como exposição principal ao mercado local. |
| SMAL11 | Traz empresas menores, com comportamento diferente das grandes empresas. |
| DIVO11 | Seleciona empresas pagadoras de dividendos, normalmente mais maduras. |
| IVVB11 | Dá exposição ao S&P 500 e ao dólar, reduzindo a dependência do Brasil. |
| GOLD11 | Funciona como ativo de proteção em momentos de estresse e inflação. |

## Metodologia

O código baixa preços ajustados diários do Yahoo Finance e a série diária do
CDI, código 12 do Banco Central. O período de **01/01/2020 a 31/12/2024** é
usado para treino. O ano de **2025** fica separado para o teste fora da amostra.
Assim, a avaliação não reutiliza os dados que determinaram os pesos.

A técnica escolhida é a maximização da razão de Sharpe em relação ao CDI. Ela
busca o melhor retorno excedente por unidade de risco. A carteira não permite
venda a descoberto, soma 100%, mantém pelo menos 5% em cada ativo e limita cada
ativo a 40%. Esses limites preservam a diversificação proposta e evitam que uma
previsão histórica faça a carteira ficar concentrada demais.

O CDI do código 12 é uma taxa percentual diária. Por isso, no programa ela é
dividida por 100 antes de ser acumulada. O percentual do CDI é calculado como:

```text
retorno anualizado da carteira / retorno anualizado do CDI * 100
```

## Como executar

É recomendado usar Python 3.11 ou mais recente:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python carteira.py
```

O programa cria a pasta `resultados/` com:

- `pesos.csv`: composição da carteira otimizada;
- `metricas_teste.csv`: retorno, risco, Sharpe, drawdown e percentual do CDI;
- `retornos_teste.csv`: retornos diários da carteira e do CDI;
- `carteira_vs_cdi.png`: evolução de R$ 1 durante o teste;
- `correlacoes.png`: correlação entre os ativos.

## Leitura dos resultados

Na execução realizada para esta entrega, a carteira rendeu **26,43%** em 2025,
equivalente a **186,24% do CDI**. A análise principal usa esse período de teste,
pois ele representa melhor como a estratégia teria se comportado com dados
ainda não vistos. Os valores podem mudar caso as fontes revisem os dados.

Rentabilidade passada não garante rentabilidade futura. A otimização é muito
sensível ao período escolhido, então esta carteira é um estudo acadêmico e não
uma recomendação real de investimento.
