"""
Script 1f - Analise consolidada (conjunto) do pre-processamento dos dois bancos.

Dependencias:
    - Rodar previamente scripts/preprocess_bus_bra.py
    - Rodar previamente scripts/preprocess_breast_lesions_usg.py
    (gera os CSVs de metricas por dataset).

Passo a passo:
    1. Valida a existencia dos CSVs de metricas de cada dataset.
    2. Le os dois CSVs e concatena apenas as colunas comuns.
    3. Salva o CSV combinado em reports/preprocessing/combined/.
    4. Gera histogramas comparativos antes vs depois para as metricas chave.
    5. Calcula resumos estatisticos por dataset e geral.
    6. Produz o relatorio de texto final com delta medio das metricas.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from preprocess_utils import (
    ensure_dir,
    summarize_metrics,
    plot_hist_compare,
    write_text_report,
)

BUS_METRICS = PROJECT_ROOT / "data" / "preprocessed" / "bus_bra" / "bus_bra_preprocessing_metrics.csv"
BREAST_METRICS = PROJECT_ROOT / "data" / "preprocessed" / "breast_lesions_usg" / "breast_lesions_usg_preprocessing_metrics.csv"
OUT_DIR = ensure_dir(PROJECT_ROOT / "reports" / "preprocessing" / "combined")


def main() -> None:
    # PASSO 1: Valida se as dependencias (CSVs por dataset) existem.
    if not BUS_METRICS.exists() or not BREAST_METRICS.exists():
        raise FileNotFoundError(
            "Rode scripts/preprocess_bus_bra.py e "
            "scripts/preprocess_breast_lesions_usg.py primeiro."
        )
    # PASSO 2: Carrega os CSVs individuais e concatena as colunas comuns.
    bus = pd.read_csv(BUS_METRICS)
    breast = pd.read_csv(BREAST_METRICS)
    common_cols = [c for c in bus.columns if c in breast.columns]
    combined = pd.concat([bus[common_cols], breast[common_cols]], ignore_index=True)
    # PASSO 3: Salva o arquivo combinado para uso posterior no projeto.
    combined.to_csv(OUT_DIR / "combined_preprocessing_metrics.csv", index=False)

    # PASSO 4: Histogramas antes vs depois no conjunto unificado.
    for col_before, col_after in [
        ("orig_iqr", "prep_iqr"),
        ("orig_dynamic_range_p90", "prep_dynamic_range_p90"),
        ("orig_std", "prep_std"),
        ("orig_mask_fraction", "prep_mask_fraction"),
    ]:
        if col_before in combined.columns and col_after in combined.columns:
            plot_hist_compare(
                combined,
                col_before,
                col_after,
                OUT_DIR / f"hist_combined_{col_before}.png",
                f"Conjunto: {col_before} vs {col_after}",
            )

    # PASSO 5: Resumos estatisticos agrupados por dataset e geral.
    summary_by_dataset = summarize_metrics(combined, "dataset") if "dataset" in combined.columns else pd.DataFrame()
    overall = summarize_metrics(combined, None)

    # PASSO 6: Escreve o relatorio final com o delta medio de cada metrica.
    write_text_report(
        OUT_DIR / "combined_preprocessing_report.txt",
        "Combined Preprocessing Report (1f)",
        [
            ("Resumo por dataset", summary_by_dataset),
            ("Resumo geral", overall),
            (
                "Colunas com maior mudanca (delta medio)",
                pd.DataFrame(
                    {
                        "metric": [
                            "iqr",
                            "dynamic_range_p90",
                            "std",
                            "mask_fraction",
                        ],
                        "delta_mean": [
                            float((combined["prep_iqr"] - combined["orig_iqr"]).mean()) if len(combined) else float("nan"),
                            float((combined["prep_dynamic_range_p90"] - combined["orig_dynamic_range_p90"]).mean()) if len(combined) else float("nan"),
                            float((combined["prep_std"] - combined["orig_std"]).mean()) if len(combined) else float("nan"),
                            float((combined["prep_mask_fraction"] - combined["orig_mask_fraction"]).mean()) if len(combined) else float("nan"),
                        ],
                    }
                ),
            ),
        ],
    )
    print(f"Combined preprocessing reports saved to {OUT_DIR}")


if __name__ == "__main__":
    main()
