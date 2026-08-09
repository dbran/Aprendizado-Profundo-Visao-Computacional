"""Script 1e - Relatório de qualidade de imagem BUS-BRA.

Passo a passo:
  1. Carrega `bus_bra_tumor_only.csv` (metadados com caminhos de imagem e mascara).
  2. Para cada linha, chama `quality_row()` que:
     - carrega a imagem e a mascara;
     - mede dimensoes, estatisticas de intensidade, borda vs centro, gradientes;
     - calcula 10 flags de artefato (missing, corrupt, mascara vazia, tumor tiny/huge,
       borda constante, baixo contraste, centro com baixa variancia).
  3. Gera resumo de flags e overview com medianas.
  4. Salva:
     - CSV por imagem com todas as metricas e flags;
     - CSV de resumo de flags;
     - TXT consolidado + histogramas e grafico de flags (PNG).
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from quality_utils import (
    ensure_dir,
    quality_row_safe,
    summarize_flags,
    write_text_report,
    plot_continuous,
    plot_flag_counts,
)

PROCESSED_CSV = PROJECT_ROOT / "data" / "processed" / "bus_bra_tumor_only.csv"
DATASET_DIR = PROJECT_ROOT / "data" / "BUSBRA"
IMAGE_DIR = DATASET_DIR / "Images"
MASK_DIR = DATASET_DIR / "Masks"
OUT_DIR = ensure_dir(PROJECT_ROOT / "reports" / "quality" / "bus_bra")


def main() -> None:
    # PASSO 1: para cada linha, gera metricas + flags com quality_row_safe.
    #   (usa wrapper seguro: erros em uma imagem NAO quebram o pipeline.)
    rows = []
    total_expected = 0
    # Primeiro conta quantas linhas existem para log de progresso.
    with PROCESSED_CSV.open(encoding="utf-8-sig", newline="") as file:
        total_expected = sum(1 for _ in csv.DictReader(file))
    print(f"[BUS-BRA] Iniciando qualidade em {total_expected} imagens...")
    with PROCESSED_CSV.open(encoding="utf-8-sig", newline="") as file:
        for idx, raw in enumerate(csv.DictReader(file), start=1):
            if idx % 100 == 0 or idx == 1 or idx == total_expected:
                print(f"  progresso: {idx}/{total_expected}")
            rows.append(
                quality_row_safe(
                    dataset="BUS-BRA",
                    case_id=raw.get("case_id", ""),
                    image_id=raw.get("image_id", ""),
                    image_file=raw.get("image_file", ""),
                    image_rel_path=raw.get("image_path", ""),
                    image_root=IMAGE_DIR,
                    tumor_mask_file=raw.get("tumor_mask_file", ""),
                    tumor_mask_rel_path=raw.get("tumor_mask_path", ""),
                    tumor_mask_root=MASK_DIR,
                    target_malignant=raw.get("target_malignant", ""),
                    extra={
                        "birads": raw.get("birads", ""),
                        "device": raw.get("device", ""),
                        "side": raw.get("side", ""),
                        "histology": raw.get("histology", ""),
                    },
                )
            )
    quality = pd.DataFrame(rows)
    corrupt_safe_fallback = int((quality["flag_corrupt_image"]).astype(int).sum())
    print(f"[BUS-BRA] Concluido. Linhas com flag_corrupt_image (safe fallback): {corrupt_safe_fallback}")
    flags_summary = summarize_flags(quality)

    # PASSO 2: salva CSVs de detalhe + resumo.
    quality.to_csv(OUT_DIR / "bus_bra_quality_per_image.csv", index=False)
    flags_summary.to_csv(OUT_DIR / "bus_bra_quality_flag_summary.csv", index=False)

    numeric = quality[
        [
            "width_px",
            "height_px",
            "aspect_ratio",
            "image_dynamic_range_p90",
            "image_iqr",
            "edge_density_p90",
            "tumor_mask_fraction",
        ]
    ].copy()
    numeric["target_malignant"] = pd.to_numeric(
        quality["target_malignant"], errors="coerce"
    )
    numeric = numeric.dropna(subset=["target_malignant"])

    # PASSO 3: histogramas de distribuicao e grafico de contagem de flags.
    for col in ["width_px", "height_px", "image_dynamic_range_p90", "tumor_mask_fraction"]:
        plot_continuous(
            numeric,
            col,
            OUT_DIR / f"hist_{col}.png",
            f"BUS-BRA: distribuição de {col}",
            hue=None,
        )
    plot_flag_counts(
        flags_summary,
        OUT_DIR / "flags_summary.png",
        "BUS-BRA: frequência dos flags de qualidade",
    )

    # PASSO 4: overview com n, flags e medianas.
    overview = pd.DataFrame(
        {
            "metric": [
                "n_images",
                "n_with_any_flag",
                "pct_with_any_flag",
                "median_width",
                "median_height",
                "median_tumor_fraction",
            ],
            "value": [
                int(len(quality)),
                int(quality["quality_any_flag"].sum()),
                float(quality["quality_any_flag"].mean() * 100.0) if len(quality) else 0.0,
                float(quality["width_px"].median()) if len(quality) else float("nan"),
                float(quality["height_px"].median()) if len(quality) else float("nan"),
                float(quality["tumor_mask_fraction"].median()) if len(quality) else float("nan"),
            ],
        }
    )
    # PASSO 5: relatorio texto consolidado.
    write_text_report(
        OUT_DIR / "bus_bra_quality_report.txt",
        "BUS-BRA Quality Report (1e)",
        [
            ("Visão geral", overview),
            ("Flags de qualidade", flags_summary),
            (
                "Top imagens com flags",
                quality[quality["quality_any_flag"]].head(20)[
                    [
                        "image_id",
                        "width_px",
                        "height_px",
                        "image_iqr",
                        "border_sd",
                        "center_sd",
                        "tumor_mask_fraction",
                        "quality_any_flag",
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
                    ]
                ],
            ),
        ],
    )
    print(f"BUS-BRA quality reports saved to {OUT_DIR}")


if __name__ == "__main__":
    main()
