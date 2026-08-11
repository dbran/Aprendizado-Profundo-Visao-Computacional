"""Script 1c - EDA bivariado Breast-LesionsUSG (variáveis explicativas × target_malignant).

Passo a passo:
  1. Carrega `breast_lesions_usg_tumor_only.csv` com tipos coerentes.
  2. Calcula balanceamento geral do alvo.
  3. Para cada variável categórica (BI-RADS, descritores, clínicos, diagnósticos):
     crosstab com taxa de malignidade e qui-quadrado.
  4. Para age_years e pixel_size_cm: média/mediana por classe + Mann-Whitney U.
  5. Gera relatório TXT, CSVs com associações/taxas e PNGs com gráficos.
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

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "breast_lesions_usg_tumor_only.csv"
OUT_DIR = ensure_dir(PROJECT_ROOT / "reports" / "eda" / "breast_lesions_usg")

CATEGORICAL = [
    "birads",
    "tissue_composition",
    "signs",
    "symptoms",
    "shape",
    "margin",
    "echogenicity",
    "posterior_features",
    "halo",
    "calcifications",
    "skin_thickening",
    "interpretation",
    "verification",
    "diagnosis",
    "classification",
]
CONTINUOUS = ["age_years", "pixel_size_cm"]


def main() -> None:
    # PASSO 1: carrega dados.
    df = load_csv(DATA_PATH)
    print(f"Breast-LesionsUSG tumor_only: {len(df)} linhas")

    target = "target_malignant"
    # PASSO 2: balanceamento geral.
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

    # PASSO 3: taxas por feature categórica + qui-quadrado.
    rates = {}
    for feature in CATEGORICAL:
        rates[feature] = crosstab_with_rates(df, feature, target)

    cat_assoc = pd.DataFrame(
        [chi_square_assoc(df, f, target) for f in CATEGORICAL]
    )
    # PASSO 4: associações contínuas.
    cont_assoc = pd.DataFrame(
        [continuous_target_assoc(df, f, target) for f in CONTINUOUS]
    )

    # PASSO 5: relatório texto agregado.
    blocks: list[tuple[str, object]] = [
        ("Balanceamento geral", overall_frame),
        ("Associacoes categoricas (chi-quadrado)", cat_assoc),
        ("Associacoes continuas (Mann-Whitney / AUC-like)", cont_assoc),
        ("Taxa de malignidade por BI-RADS", rates["birads"]),
        ("Taxa de malignidade por shape", rates["shape"]),
        ("Taxa de malignidade por margin", rates["margin"]),
        ("Taxa de malignidade por echogenicity", rates["echogenicity"]),
        ("Taxa de malignidade por posterior_features", rates["posterior_features"]),
        ("Taxa de malignidade por skin_thickening", rates["skin_thickening"]),
        ("Taxa de malignidade por interpretation", rates["interpretation"]),
        ("Taxa de malignidade por diagnosis", rates["diagnosis"]),
    ]
    save_text_report(
        OUT_DIR / "breast_lesions_usg_eda_report.txt",
        "Breast-LesionsUSG EDA (1c)",
        blocks,
    )

    # PASSO 6: gráficos de barra + boxplots.
    compact_features = [
        "birads",
        "shape",
        "margin",
        "echogenicity",
        "posterior_features",
        "halo",
        "calcifications",
        "skin_thickening",
    ]
    for feature in compact_features:
        plot_rate_bar(
            rates[feature],
            feature,
            OUT_DIR / f"rate_by_{feature}.png",
            title=f"Breast-LesionsUSG: taxa de malignidade por {feature}",
        )
    for feature in CONTINUOUS:
        plot_box_target(
            df,
            feature,
            OUT_DIR / f"box_{feature}_by_target.png",
            title=f"Breast-LesionsUSG: {feature} por desfecho",
        )

    # PASSO 7: salva CSVs para consultas futuras.
    cat_assoc.to_csv(OUT_DIR / "associations_categorical.csv", index=False)
    cont_assoc.to_csv(OUT_DIR / "associations_continuous.csv", index=False)
    for feature, table in rates.items():
        table.to_csv(OUT_DIR / f"rate_by_{feature}.csv", index=False)

    print(f"Relatorios salvos em: {OUT_DIR}")


if __name__ == "__main__":
    main()
