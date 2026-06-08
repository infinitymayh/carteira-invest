"""Otimização e avaliação de uma carteira diversificada de ETFs."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import yfinance as yf
from scipy.optimize import minimize


ATIVOS = {
    "BOVA11.SA": "Ações brasileiras de grande capitalização",
    "SMAL11.SA": "Empresas brasileiras menores e com maior potencial",
    "DIVO11.SA": "Ações brasileiras com histórico de dividendos",
    "IVVB11.SA": "Ações dos Estados Unidos e exposição ao dólar",
    "GOLD11.SA": "Ouro, usado como proteção e diversificação",
}

INICIO = "2020-01-01"
FIM_TREINO = "2024-12-31"
INICIO_TESTE = "2025-01-01"
FIM_TESTE = "2025-12-31"
DIAS_UTEIS = 252
PESO_MINIMO = 0.05
PESO_MAXIMO = 0.40
PASTA_SAIDA = Path("resultados")


def baixar_precos() -> pd.DataFrame:
    """Baixa preços ajustados e deixa as séries alinhadas."""
    dados = yf.download(
        list(ATIVOS),
        start=INICIO,
        end=pd.Timestamp(FIM_TESTE) + pd.Timedelta(days=1),
        auto_adjust=True,
        progress=False,
    )
    precos = dados["Close"].copy()
    precos = precos.dropna()

    if precos.empty:
        raise RuntimeError("Não foi possível baixar preços do Yahoo Finance.")

    return precos


def baixar_cdi() -> pd.Series:
    """Baixa a taxa diária do CDI no SGS do Banco Central."""
    inicio = pd.Timestamp(INICIO).strftime("%d/%m/%Y")
    fim = pd.Timestamp(FIM_TESTE).strftime("%d/%m/%Y")
    url = (
        "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados"
        f"?formato=json&dataInicial={inicio}&dataFinal={fim}"
    )
    resposta = requests.get(url, timeout=60)
    resposta.raise_for_status()
    dados = resposta.json()

    cdi = pd.DataFrame(dados)
    if cdi.empty:
        raise RuntimeError("Não foi possível baixar o CDI no Banco Central.")

    cdi["data"] = pd.to_datetime(cdi["data"], format="%d/%m/%Y")
    cdi["valor"] = pd.to_numeric(cdi["valor"].str.replace(",", ".")) / 100
    return cdi.set_index("data")["valor"].sort_index().rename("CDI")


def metricas(retornos: pd.Series, cdi: pd.Series) -> dict[str, float]:
    """Calcula as medidas mais usadas na análise da carteira."""
    retornos = retornos.dropna()
    cdi = cdi.reindex(retornos.index).dropna()
    retornos = retornos.reindex(cdi.index)

    retorno_acumulado = (1 + retornos).prod() - 1
    retorno_anual = (1 + retorno_acumulado) ** (DIAS_UTEIS / len(retornos)) - 1
    cdi_acumulado = (1 + cdi).prod() - 1
    cdi_anual = (1 + cdi_acumulado) ** (DIAS_UTEIS / len(cdi)) - 1
    volatilidade = retornos.std() * np.sqrt(DIAS_UTEIS)
    excesso = retorno_anual - cdi_anual
    sharpe = excesso / volatilidade if volatilidade > 0 else np.nan

    riqueza = (1 + retornos).cumprod()
    drawdown = riqueza / riqueza.cummax() - 1

    return {
        "retorno_acumulado": retorno_acumulado,
        "retorno_anualizado": retorno_anual,
        "volatilidade_anualizada": volatilidade,
        "sharpe_vs_cdi": sharpe,
        "max_drawdown": drawdown.min(),
        "cdi_acumulado": cdi_acumulado,
        "cdi_anualizado": cdi_anual,
        "percentual_do_cdi": 100 * retorno_anual / cdi_anual,
    }


def otimizar(retornos_treino: pd.DataFrame, cdi_treino: pd.Series) -> np.ndarray:
    """Encontra a carteira de maior Sharpe, respeitando os limites."""
    media_anual = retornos_treino.mean().to_numpy() * DIAS_UTEIS
    cov_anual = retornos_treino.cov().to_numpy() * DIAS_UTEIS
    taxa_livre_risco = cdi_treino.reindex(retornos_treino.index).mean() * DIAS_UTEIS
    n_ativos = retornos_treino.shape[1]

    def sharpe_negativo(pesos: np.ndarray) -> float:
        retorno = pesos @ media_anual
        risco = np.sqrt(pesos @ cov_anual @ pesos)
        return -((retorno - taxa_livre_risco) / risco)

    chute_inicial = np.repeat(1 / n_ativos, n_ativos)
    limites = [(PESO_MINIMO, PESO_MAXIMO)] * n_ativos
    restricao = {"type": "eq", "fun": lambda pesos: pesos.sum() - 1}

    solucao = minimize(
        sharpe_negativo,
        chute_inicial,
        method="SLSQP",
        bounds=limites,
        constraints=restricao,
        options={"maxiter": 2_000, "ftol": 1e-12},
    )
    if not solucao.success:
        raise RuntimeError(f"A otimização falhou: {solucao.message}")
    return solucao.x


def salvar_graficos(
    retornos_teste: pd.DataFrame, retorno_carteira: pd.Series, cdi_teste: pd.Series
) -> None:
    """Cria dois gráficos simples para colocar nos vídeos."""
    plt.style.use("seaborn-v0_8-whitegrid")

    comparacao = pd.DataFrame(
        {
            "Carteira otimizada": (1 + retorno_carteira).cumprod(),
            "CDI": (1 + cdi_teste.reindex(retorno_carteira.index)).cumprod(),
        }
    ).dropna()
    ax = comparacao.plot(figsize=(10, 6), linewidth=2)
    ax.set(title="Desempenho fora da amostra - 2025", ylabel="R$ acumulado por R$ 1")
    plt.tight_layout()
    plt.savefig(PASTA_SAIDA / "carteira_vs_cdi.png", dpi=180)
    plt.close()

    corr = retornos_teste.corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    imagem = ax.imshow(corr, cmap="RdYlBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr)), corr.index)
    fig.colorbar(imagem, ax=ax, label="Correlação")
    ax.set_title("Correlação dos retornos no período de teste")
    plt.tight_layout()
    plt.savefig(PASTA_SAIDA / "correlacoes.png", dpi=180)
    plt.close()


def main() -> None:
    PASTA_SAIDA.mkdir(exist_ok=True)
    precos = baixar_precos()
    retornos = precos.pct_change(fill_method=None).dropna()
    cdi = baixar_cdi()

    treino = retornos.loc[:FIM_TREINO]
    teste = retornos.loc[INICIO_TESTE:FIM_TESTE]
    cdi_treino = cdi.loc[:FIM_TREINO]
    cdi_teste = cdi.loc[INICIO_TESTE:FIM_TESTE]

    pesos = otimizar(treino, cdi_treino)
    retorno_carteira = teste @ pesos
    resumo = metricas(retorno_carteira, cdi_teste)

    tabela_pesos = pd.DataFrame(
        {
            "ativo": retornos.columns,
            "peso": pesos,
            "peso_percentual": pesos * 100,
            "justificativa": [ATIVOS[ativo] for ativo in retornos.columns],
        }
    ).sort_values("peso", ascending=False)
    tabela_metricas = pd.DataFrame.from_dict(resumo, orient="index", columns=["valor"])

    tabela_pesos.to_csv(PASTA_SAIDA / "pesos.csv", index=False)
    tabela_metricas.to_csv(PASTA_SAIDA / "metricas_teste.csv")
    pd.concat([retorno_carteira.rename("carteira"), cdi_teste], axis=1).to_csv(
        PASTA_SAIDA / "retornos_teste.csv"
    )
    salvar_graficos(teste, retorno_carteira, cdi_teste)

    print("\nPESOS DA CARTEIRA")
    print(tabela_pesos[["ativo", "peso_percentual"]].to_string(index=False))
    print("\nRESULTADOS FORA DA AMOSTRA (2025)")
    for nome, valor in resumo.items():
        if nome == "percentual_do_cdi":
            print(f"{nome:25s}: {valor:.2f}%")
        elif nome == "sharpe_vs_cdi":
            print(f"{nome:25s}: {valor:.2f}")
        else:
            print(f"{nome:25s}: {valor:.2%}")
    print(f"\nArquivos salvos em: {PASTA_SAIDA.resolve()}")


if __name__ == "__main__":
    main()
