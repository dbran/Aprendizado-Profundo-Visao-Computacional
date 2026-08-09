from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import chi2_contingency, mannwhitneyu

sns.set_theme(style="whitegrid")

# Utilitários compartilhados de EDA bivariado.
# Usados pelos scripts do item 1c para:
#   1. Carregar os CSVs tumor_only já com tipos numéricos coerentes.
#   2. Computar tabelas cruzadas com taxa de malignidade por categoria.
#   3. Testar associação categórica (qui-quadrado) e contínua (Mann-Whitney U / AUC-like).
#   4. Gerar gráficos de barra de taxa e boxplots por desfecho.
#   5. Salvar relatórios texto agregados.


def safe_int(value) -> int:
    """Força conversão para inteiro aceitando entradas numéricas ou textuais.

    Usado quando campos como BI-RADS chegam como "4.0" ou texto "4a".
    """
    try:
        return int(value)
    except Exception:
        return int(float(value))


def load_csv(path: Path) -> pd.DataFrame:
    """Carrega um CSV padronizado do projeto com coerção de tipos.

    Passo a passo:
      1. Verifica que o arquivo existe (erro claro se não existir).
      2. Lê como CSV.
      3. Converte target_malignant para Int64 (inteiro com NA).
      4. Converte colunas comuns (birads, width, height, age_years) para numérico.
    """
    if not path.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {path}")
    frame = pd.read_csv(path)
    if "target_malignant" in frame.columns:
        frame["target_malignant"] = pd.to_numeric(
            frame["target_malignant"], errors="coerce"
        ).astype("Int64")
    for col in ["birads", "width", "height", "age_years"]:
        if col in frame.columns:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
    return frame


def crosstab_with_rates(
    frame: pd.DataFrame,
    feature: str,
    target: str = "target_malignant",
) -> pd.DataFrame:
    """Gera tabela cruzada: n_benigno, n_maligno, total e taxa de malignidade.

    Útil para inspecionar rapidamente como a taxa muda por categoria de uma
    variável explicativa.
    """
    subset = frame[[feature, target]].dropna()
    if subset.empty:
        return pd.DataFrame(
            columns=[feature, "n_benign", "n_malignant", "n_total", "rate_malignant"]
        )
    tab = pd.crosstab(subset[feature], subset[target])
    for col in [0, 1]:
        if col not in tab.columns:
            tab[col] = 0
    tab = tab.rename(columns={0: "n_benign", 1: "n_malignant"})
    tab["n_total"] = tab["n_benign"] + tab["n_malignant"]
    tab["rate_malignant"] = np.where(
        tab["n_total"] > 0, tab["n_malignant"] / tab["n_total"], np.nan
    )
    tab = tab.reset_index()
    return tab[[feature, "n_benign", "n_malignant", "n_total", "rate_malignant"]]


def chi_square_assoc(
    frame: pd.DataFrame,
    feature: str,
    target: str = "target_malignant",
    min_expected: float = 5.0,
) -> dict[str, object]:
    """Teste qui-quadrado de associação entre uma feature categórica e o alvo.

    Passo a passo:
      1. Remove NAs.
      2. Monta tabela de contingência 2×K.
      3. Aplica chi2_contingency, captura chi2, p-valor e graus de liberdade.
      4. Marca observação "expected<X" se pelo menos 1 casa da matriz esperada estiver abaixo de min_expected.
    """
    subset = frame[[feature, target]].dropna()
    result: dict[str, object] = {
        "feature": feature,
        "n": int(len(subset)),
        "chi2": np.nan,
        "pvalue": np.nan,
        "dof": np.nan,
        "note": "",
    }
    if subset.empty:
        result["note"] = "no data"
        return result
    tab = pd.crosstab(subset[feature], subset[target])
    if tab.shape[0] < 2 or tab.shape[1] < 2:
        result["note"] = "single_level"
        return result
    try:
        chi2, pvalue, dof, expected = chi2_contingency(tab)
        result["chi2"] = float(chi2)
        result["pvalue"] = float(pvalue)
        result["dof"] = int(dof)
        if np.any(expected < min_expected):
            result["note"] = f"expected<{min_expected}"
    except Exception as exc:
        result["note"] = f"error:{type(exc).__name__}"
    return result


def continuous_target_assoc(
    frame: pd.DataFrame,
    feature: str,
    target: str = "target_malignant",
) -> dict[str, object]:
    """Associação entre variável contínua e o alvo binário usando Mann-Whitney U.

    Passo a passo:
      1. Remove NAs e separa amostras benigna vs maligna.
      2. Calcula média e mediana em cada grupo.
      3. Roda Mann-Whitney two-sided e calcula AUC-like = U/(n_maligno * n_benigno).
    """
    subset = frame[[feature, target]].dropna()
    result = {
        "feature": feature,
        "n": int(len(subset)),
        "mean_benign": np.nan,
        "mean_malignant": np.nan,
        "median_benign": np.nan,
        "median_malignant": np.nan,
        "auc_like": np.nan,
        "pvalue": np.nan,
        "note": "",
    }
    if subset.empty:
        result["note"] = "no data"
        return result
    benign = subset.loc[subset[target] == 0, feature].to_numpy(dtype=float)
    malignant = subset.loc[subset[target] == 1, feature].to_numpy(dtype=float)
    if len(benign) == 0 or len(malignant) == 0:
        result["note"] = "one_class_empty"
        return result
    result["mean_benign"] = float(np.nanmean(benign))
    result["mean_malignant"] = float(np.nanmean(malignant))
    result["median_benign"] = float(np.nanmedian(benign))
    result["median_malignant"] = float(np.nanmedian(malignant))
    try:
        u_stat, pvalue = mannwhitneyu(malignant, benign, alternative="two-sided")
        result["pvalue"] = float(pvalue)
        result["auc_like"] = float(u_stat / (len(malignant) * len(benign)))
    except Exception as exc:
        result["note"] = f"error:{type(exc).__name__}"
    return result


def summarize_associations(
    frame: pd.DataFrame,
    categorical: Iterable[str],
    continuous: Iterable[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aplica os testes de associação em lote e retorna dois DataFrames.

    Retorno: (associações categóricas, associações contínuas).
    """
    cat_rows = [chi_square_assoc(frame, f) for f in categorical]
    cont_rows = (
        [continuous_target_assoc(frame, f) for f in continuous]
        if continuous is not None
        else []
    )
    return pd.DataFrame(cat_rows), pd.DataFrame(cont_rows)


def ensure_dir(path: Path) -> Path:
    """Cria a pasta (e pais) se não existir; retorna o próprio Path."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_text_report(
    path: Path,
    title: str,
    blocks: list[tuple[str, object]],
) -> None:
    """Salva relatório textual com seções (título da seção + DataFrame ou texto)."""
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as file:
        file.write(f"# {title}\n\n")
        for heading, payload in blocks:
            file.write(f"## {heading}\n\n")
            if isinstance(payload, pd.DataFrame):
                file.write(payload.to_string(index=False))
                file.write("\n\n")
            else:
                file.write(str(payload))
                file.write("\n\n")


def plot_rate_bar(
    frame: pd.DataFrame,
    feature: str,
    out: Path,
    title: str | None = None,
    figsize: tuple[int, int] = (10, 5),
    rotate: int | None = 45,
) -> None:
    """Gráfico de barras com taxa de malignidade por categoria e n no topo.

    Ordem das barras:
      - Numérica: ordenada por valor.
      - Categórica: ordenada por taxa descendente.
    """
    if frame.empty:
        return
    ensure_dir(out.parent)
    fig, ax = plt.subplots(figsize=figsize)
    order = (
        sorted(frame[feature].astype(str).unique().tolist())
        if pd.api.types.is_numeric_dtype(frame[feature])
        else frame.sort_values("rate_malignant", ascending=False)[feature].tolist()
    )
    display = frame.copy()
    display[feature] = display[feature].astype(str)
    display = display.set_index(feature).loc[order].reset_index()
    ax.bar(display[feature], display["rate_malignant"], color="#4c72b0")
    for i, row in display.iterrows():
        ax.text(
            i,
            row["rate_malignant"],
            f"{row['rate_malignant']:.1%}\n(n={int(row['n_total'])})",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylabel("Taxa de malignidade")
    ax.set_xlabel(feature)
    ax.set_title(title or f"Taxa de malignidade por {feature}")
    ax.set_ylim(0, 1.05)
    if rotate:
        plt.setp(ax.get_xticklabels(), rotation=rotate, ha="right")
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def plot_box_target(
    frame: pd.DataFrame,
    feature: str,
    out: Path,
    title: str | None = None,
    figsize: tuple[int, int] = (6, 5),
) -> None:
    """Boxplot da variável contínua separado por desfecho (benigno x maligno)."""
    subset = frame[[feature, "target_malignant"]].dropna()
    if subset.empty:
        return
    ensure_dir(out.parent)
    display = subset.copy()
    display["desfecho"] = display["target_malignant"].map({0: "Benigno", 1: "Maligno"})
    fig, ax = plt.subplots(figsize=figsize)
    sns.boxplot(
        data=display,
        x="desfecho",
        y=feature,
        order=["Benigno", "Maligno"],
        hue="desfecho",
        hue_order=["Benigno", "Maligno"],
        ax=ax,
        palette=["#55a868", "#c44e52"],
        legend=False,
    )
    ax.set_title(title or f"Distribuição de {feature} por desfecho")
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)
