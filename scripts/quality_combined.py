"""Script 1e - Relatório de qualidade conjunto (BUS-BRA + Breast-LesionsUSG).

Dependencias: deve rodar depois de quality_bus_bra.py e quality_breast_lesions_usg.py.

Passo a passo:
  1. Le os dois CSVs de qualidade por imagem gerados nos datasets individuais.
  2. Concatena usando apenas colunas comuns.
  3. Gera resumo por dataset: contagens de flags, medianas.
  4. Plota histogramas por dataset (hue = dataset) e grafico de flags por dataset.
  5. Salva CSV combinado, CSV de resumo e relatorio TXT consolidado.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from quality_utils import (
    ensure_dir,
    summarize_flags,
    write_text_report,
    plot_continuous,
    plot_flag_counts,
)

REPORTS_ROOT = PROJECT_ROOT / "reports" / "quality"
BUS_BRA_Q = REPORTS_ROOT / "bus_bra" / "bus_bra_quality_per_image.csv"
BREAST_Q = (
    REPORTS_ROOT
    / "breast_lesions_usg"
    / "breast_lesions_usg_quality_per_image.csv"
)
OUT_DIR = ensure_dir(PROJECT_ROOT / "reports" / "quality" / "combined")


def main() -> None:
    # PASSO 1: verifica dependencias (precisa dos dois CSVs por dataset).
    if not BUS_BRA_Q.exists() or not BREAST_Q.exists():
        raise FileNotFoundError(
            "Rode primeiro scripts/quality_bus_bra.py e "
            "scripts/quality_breast_lesions_usg.py para gerar os CSVs por imagem."
        )

    # PASSO 2: le e concatena (colunas comuns).
    bus = pd.read_csv(BUS_BRA_Q)
    bus["dataset"] = "BUS-BRA"
    breast = pd.read_csv(BREAST_Q)
    breast["dataset"] = "Breast-LesionsUSG"

    common_cols = [c for c in bus.columns if c in breast.columns]
    combined = pd.concat([bus[common_cols], breast[common_cols]], ignore_index=True)

    # PASSO 3: resumo por dataset com flags e medianas.
    summary_rows = []
    flag_cols = [
        "flag_missing_image",
        "flag_missing_mask",
        "flag_corrupt_image",
        "flag_corrupt_mask",
        "flag_mask_empty",
        "flag_tumor_tiny",
        "flag_tumor_huge",
        "flag_image_constant_border",
        "flag_image_low_contrast",
        "flag_image_center_low_std",
        "quality_any_flag",
    ]
    for dataset_name, subset in combined.groupby("dataset"):
        total = len(subset)
        row = {"dataset": dataset_name, "n_images": total}
        for flag in flag_cols:
            count = int(subset[flag].astype(bool).sum()) if total else 0
            row[flag] = count
            row[f"{flag}_frac"] = float(count / total) if total else 0.0
        for metric in ["width_px", "height_px", "tumor_mask_fraction", "image_iqr"]:
            row[f"median_{metric}"] = (
                float(subset[metric].median()) if total else float("nan")
            )
        summary_rows.append(row)
    summary = pd.DataFrame(summary_rows)

    # PASSO 4: salva CSVs combinados.
    combined.to_csv(OUT_DIR / "combined_quality_per_image.csv", index=False)
    summary.to_csv(OUT_DIR / "combined_quality_summary.csv", index=False)

    # PASSO 5: histogramas comparando hue por dataset.
    for col in [
        "width_px",
        "height_px",
        "tumor_mask_fraction",
        "image_iqr",
    ]:
        plot_continuous(
            combined,
            col,
            OUT_DIR / f"hist_{col}_by_dataset.png",
            f"Conjunto: distribuição de {col} por dataset",
            hue="dataset",
        )
    # PASSO 6: grafico de flags por dataset.
    for dataset_name, subset in combined.groupby("dataset"):
        plot_flag_counts(
            summarize_flags(subset),
            OUT_DIR / f"flags_summary_{dataset_name}.png",
            f"Conjunto: frequência dos flags ({dataset_name})",
        )

    # PASSO 7: relatorio texto consolidado.
    write_text_report(
        OUT_DIR / "combined_quality_report.txt",
        "Combined Quality Report (1e)",
        [
            ("Resumo por dataset", summary),
            ("Flags de qualidade (dataset combinado)", summarize_flags(combined)),
            (
                "Total de imagens com qualquer flag",
                pd.DataFrame(
                    {
                        "dataset": list(summary["dataset"]) + ["TOTAL"],
                        "n_images": list(summary["n_images"]) + [int(len(combined))],
                        "any_flag": list(summary["quality_any_flag"]) + [int(combined["quality_any_flag"].sum())],
                        "any_flag_frac": list(summary["quality_any_flag_frac"]) + [float(combined["quality_any_flag"].mean())],
                    }
                ),
            ),
        ],
    )
    print(f"Combined quality reports saved to {OUT_DIR}")


if __name__ == "__main__":
    main()
