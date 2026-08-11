"""
Script 1f - Pre-processamento do banco Breast-LesionsUSG.

Dependencias:
    - Rodar previamente scripts/organizar_breast_lesions.py
      (gera breast_lesions_usg_tumor_only.csv).

Passo a passo:
    1. Carrega a configuracao do pipeline (PreprocessConfig) e os paths de saida.
    2. Itera cada linha do CSV de imagens com tumor.
    3. Executa o pipeline crop->CLAHE->resize->normalizacao via preprocess_pair.
    4. Calcula metricas de intensidade e mascara antes e depois.
    5. Salva imagens/mascaras PNG pre-processadas e acumula metadados/metricas.
    6. Persiste CSV de metricas, CSV de metadados e JSON de configuracao.
    7. Gera histogramas comparativos e relatorio de texto final.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from preprocess_utils import (
    PreprocessConfig,
    ensure_dir,
    preprocess_pair,
    write_outputs,
    image_stats_uint8,
    mask_stats,
    summarize_metrics,
    plot_hist_compare,
    write_text_report,
)

DATASET = "Breast-LesionsUSG"
INPUT_CSV = PROJECT_ROOT / "data" / "processed" / "breast_lesions_usg_tumor_only.csv"
OUT_ROOT = ensure_dir(PROJECT_ROOT / "data" / "preprocessed" / "breast_lesions_usg")
OUT_IMAGES = ensure_dir(OUT_ROOT / "images")
OUT_MASKS = ensure_dir(OUT_ROOT / "masks")
REPORT_DIR = ensure_dir(PROJECT_ROOT / "reports" / "preprocessing" / "breast_lesions_usg")

# PASSO 1: Definicao dos hiperparametros do pipeline de pre-processamento.
CFG = PreprocessConfig(
    crop_with_mask=True,
    crop_square_margin=0.15,
    use_clahe=True,
    clahe_clip_limit=2.0,
    clahe_tile_grid_size=(8, 8),
    target_size=256,
    normalize=True,
    dataset=DATASET,
)


def main() -> None:
    rows_metrics = []
    rows_metadata = []
    # PASSO 2: Itera sobre cada imagem valida (com tumor) listada no CSV.
    with INPUT_CSV.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for raw in reader:
            image_rel = raw.get("image_path", "")
            mask_rel = raw.get("tumor_mask_path", "")
            image_src = PROJECT_ROOT / image_rel if image_rel else None
            mask_src = PROJECT_ROOT / mask_rel if mask_rel else None
            if not image_src or not image_src.exists():
                rows_metrics.append({"image_id": raw.get("image_id", ""), "ok": False})
                continue
            # PASSO 3: Aplica o pipeline completo de pre-processamento (crop/CLAHE/resize/norm).
            result = preprocess_pair(image_src, mask_src, CFG)
            if not result.get("ok"):
                rows_metrics.append({"image_id": raw.get("image_id", ""), "ok": False})
                continue
            image_id = raw.get("image_id", "")
            orig_im = result["original_image"]
            orig_mask = result["original_mask"]
            prep_im = result["preprocessed_image"]
            prep_mask = result["preprocessed_mask"]
            bbox = result["crop_bbox"]
            pad = result["pad_params"]
            # PASSO 4: Calcula metricas de qualidade antes (orig) e depois (prep).
            orig_s = image_stats_uint8(orig_im)
            prep_s = image_stats_uint8(prep_im)
            orig_ms = mask_stats(orig_mask) if orig_mask is not None else {"pixels": 0, "fraction": 0.0, "bbox_h": 0, "bbox_w": 0}
            prep_ms = mask_stats(prep_mask) if prep_mask is not None else {"pixels": 0, "fraction": 0.0, "bbox_h": 0, "bbox_w": 0}
            # PASSO 5: Escreve PNGs da imagem e mascara pre-processadas; atualiza listas.
            image_out_rel, mask_out_rel = write_outputs(
                dataset="breast_lesions_usg",
                image_id=image_id,
                image=prep_im,
                mask=prep_mask,
                out_images=OUT_IMAGES,
                out_masks=OUT_MASKS,
            )
            metrics = {
                "dataset": DATASET,
                "image_id": image_id,
                "case_id": raw.get("case_id", ""),
                "birads": raw.get("birads", ""),
                "target_malignant": raw.get("target_malignant", ""),
                "orig_width": int(orig_im.shape[1]),
                "orig_height": int(orig_im.shape[0]),
                "orig_mean": orig_s["mean"],
                "orig_std": orig_s["std"],
                "orig_iqr": orig_s["iqr"],
                "orig_dynamic_range_p90": orig_s["dynamic_range_p90"],
                "orig_mask_fraction": orig_ms["fraction"],
                "prep_mean": prep_s["mean"],
                "prep_std": prep_s["std"],
                "prep_iqr": prep_s["iqr"],
                "prep_dynamic_range_p90": prep_s["dynamic_range_p90"],
                "prep_mask_fraction": prep_ms["fraction"],
                "bbox_y0": int(bbox[0]),
                "bbox_y1": int(bbox[1]),
                "bbox_x0": int(bbox[2]),
                "bbox_x1": int(bbox[3]),
                "pad_top": int(pad[0]),
                "pad_bottom": int(pad[1]),
                "pad_left": int(pad[2]),
                "pad_right": int(pad[3]),
                "prep_ok": True,
            }
            rows_metrics.append(metrics)
            meta = dict(raw)
            meta["preprocessed_image_path"] = image_out_rel
            meta["preprocessed_mask_path"] = mask_out_rel
            rows_metadata.append(meta)

    # PASSO 6: Persiste arquivos consolidados (metricas, metadados e configuracao).
    metrics = pd.DataFrame(rows_metrics)
    metadata = pd.DataFrame(rows_metadata)
    metrics.to_csv(OUT_ROOT / "breast_lesions_usg_preprocessing_metrics.csv", index=False)
    metadata.to_csv(OUT_ROOT / "breast_lesions_usg_preprocessed_metadata.csv", index=False)
    with (OUT_ROOT / "breast_lesions_usg_preprocess_config.json").open("w", encoding="utf-8") as f:
        json.dump(CFG.__dict__, f, indent=2)

    # PASSO 7: Gera visualizacoes (histogramas) e o relatorio final em texto.
    for col in [("orig_iqr", "prep_iqr"), ("orig_dynamic_range_p90", "prep_dynamic_range_p90"),
                ("orig_std", "prep_std")]:
        plot_hist_compare(
            metrics,
            col[0],
            col[1],
            REPORT_DIR / f"hist_compare_{col[0]}.png",
            f"Breast-LesionsUSG: {col[0]} antes vs depois do pré-processamento",
        )

    summary = summarize_metrics(metrics, None)
    write_text_report(
        REPORT_DIR / "breast_lesions_usg_preprocessing_report.txt",
        "Breast-LesionsUSG Preprocessing Report (1f)",
        [
            ("Configuracao", pd.DataFrame([CFG.__dict__])),
            ("Metricas gerais antes vs depois", summary),
            ("Amostra de metricas", metrics.head(20)),
        ],
    )
    print(f"Breast-LesionsUSG preprocessamento salvo em: {OUT_ROOT}")
    print(f"Breast-LesionsUSG relatorios salvos em: {REPORT_DIR}")


if __name__ == "__main__":
    main()
