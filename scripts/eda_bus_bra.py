"""Script 1c - EDA bivariado BUS-BRA (variáveis explicativas × target_malignant).

Passo a passo:
  1. Carrega `bus_bra_tumor_only.csv` com tipos coerentes.
  2. Calcula balanceamento geral do alvo.
  3. Para cada variável categórica: crosstab com taxa de malignidade e qui-quadrado.
  4. Para cada variável contínua: média/mediana por classe + Mann-Whitney U (AUC-like).
  5. Gera:
     - `reports/eda/bus_bra/bus_bra_eda_report.txt` (relatório consolidado).
     - CSVs com associações e taxas por feature.
     - PNGs com gráficos de barra (taxa) e boxplot por desfecho.
"""

from pathlib import Path
import sys

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from eda_utils import (
    load_csv,
    crosstab_with_rates,
    chi_square_assoc,
    continuous_target_assoc,
    ensure_dir,
    save_text_report,
    plot_rate_bar,
    plot_box_target,
)

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "bus_bra_tumor_only.csv"
OUT_DIR = ensure_dir(PROJECT_ROOT / "reports" / "eda" / "bus_bra")

# Variáveis analisadas no BUS-BRA
CATEGORICAL = [
    "birads",
    "device",
    "side",
    "histology",
    "classification",
]
CONTINUOUS = ["width", "height"]


def main() -> None:
    # PASSO 1: carrega os dados com coerção de tipos.
    df = load_csv(DATA_PATH)
    print(f"BUS-BRA tumor_only: {len(df)} linhas")

    target = "target_malignant"
    # PASSO 2: balanço geral do alvo (1d - balanceamento).
    overall = df[target].value_counts(dropna=False).sort_index()
    overall_frame = pd.DataFrame(
        {
            "classe": overall.index.map(
                lambda x: "sem_dado" if pd.isna(x) else ("benigno" if x == 0 else "maligno")
            ),
            "contagem": overall.values,
            "taxa": overall.values / overall.values.sum(),
        }
    )

    # PASSO 3: taxa de malignidade por categoria (cada feature categórica).
    rates = {}
    for feature in CATEGORICAL:
        rates[feature] = crosstab_with_rates(df, feature, target)

    cat_assoc = pd.DataFrame(
        [chi_square_assoc(df, f, target) for f in CATEGORICAL]
    )
    # PASSO 4: associação com features contínuas.
    cont_assoc = pd.DataFrame(
        [continuous_target_assoc(df, f, target) for f in CONTINUOUS]
    )

    # PASSO 5: salva relatório texto agregado.
    blocks: list[tuple[str, object]] = [
        ("Balanceamento geral", overall_frame),
        ("Associacoes categoricas (chi-quadrado)", cat_assoc),
        ("Associacoes continuas (Mann-Whitney / AUC-like)", cont_assoc),
        ("Taxa de malignidade por BI-RADS", rates["birads"]),
        ("Taxa de malignidade por device", rates["device"]),
        ("Taxa de malignidade por side", rates["side"]),
        ("Taxa de malignidade por histology", rates["histology"]),
    ]
    save_text_report(OUT_DIR / "bus_bra_eda_report.txt", "BUS-BRA EDA (1c)", blocks)

    # PASSO 6: gráficos - barras de taxa e boxplots contínuos.
    for feature in ["birads", "device", "side"]:
        plot_rate_bar(
            rates[feature],
            feature,
            OUT_DIR / f"rate_by_{feature}.png",
            title=f"BUS-BRA: taxa de malignidade por {feature}",
        )
    for feature in CONTINUOUS:
        plot_box_target(
            df,
            feature,
            OUT_DIR / f"box_{feature}_by_target.png",
            title=f"BUS-BRA: {feature} por desfecho",
        )

    # PASSO 7: CSVs brutos para consumo posterior.
    cat_assoc.to_csv(OUT_DIR / "associations_categorical.csv", index=False)
    cont_assoc.to_csv(OUT_DIR / "associations_continuous.csv", index=False)
    for feature, table in rates.items():
        table.to_csv(OUT_DIR / f"rate_by_{feature}.csv", index=False)

    print(f"Relatorios salvos em: {OUT_DIR}")


if __name__ == "__main__":
    main()
