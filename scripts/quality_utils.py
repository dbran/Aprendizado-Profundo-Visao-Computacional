from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import cv2
from PIL import Image

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

# Utilitários compartilhados de qualidade de imagem (item 1e).
# Gera:
#   1. Métricas por imagem (dimensões, intensidade, borda vs centro, gradientes).
#   2. Métricas por máscara (fração, bbox).
#   3. 10 flags de artefato (missing/corrupt, máscara vazia, tumor tiny/huge,
#      borda constante, baixo contraste, centro com baixa variância).
#   4. Resumos de flags e histogramas.

# Constantes de calibracao dos artefatos
ARTIFACT_BORDER_FRAC = 0.04          # fracao de borda a considerar (4%)
ARTIFACT_BORDER_SD = 2.5              # SD abaixo = considerado constante
ARTIFACT_LOW_CONTRAST_IQR = 25.0      # IQR de intensidade abaixo = baixo contraste
ARTIFACT_EMPTY_MASK_THRESHOLD = 4     # menos que 4 pixels = mascara vazia
ARTIFACT_SMALL_TUMOR_FRAC = 0.001     # fracao abaixo = tumor muito pequeno
ARTIFACT_LARGE_TUMOR_FRAC = 0.90      # fracao acima = tumor enorme (quase imagem toda)


def ensure_dir(path: Path) -> Path:
    """Cria a pasta (e pais) se nao existir."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_grayscale(path: Path) -> np.ndarray | None:
    """Carrega imagem em escala de cinza uint8. Retorna None se inexistente ou corrompida.

    Captura tambem erros inesperados (ex.: timeout, path com caracteres, IOError) e
    imprime aviso para facil identificacao da imagem com problema.
    """
    if not path.exists():
        return None
    try:
        try:
            with Image.open(path) as img:
                arr = np.asarray(img.convert("L"), dtype=np.uint8)
            return arr
        except (Exception) as exc:
            print(f"[AVISO] load_grayscale falhou em '{path}': {type(exc).__name__}: {exc}")
            return None
    except Exception as exc2:
        # Camada extra de seguranca para erros imprevisiveis (unicode, path etc)
        print(f"[AVISO] load_grayscale ERRO CRITICO em '{path}': {type(exc2).__name__}: {exc2}")
        return None


def load_mask(path: Path) -> np.ndarray | None:
    """Carrega mascara e binariza em 0/1 (threshold > 127)."""
    img = load_grayscale(path)
    if img is None:
        return None
    return (img > 127).astype(np.uint8)


def border_fraction(height: int, width: int, frac: float = ARTIFACT_BORDER_FRAC) -> tuple[int, int, int, int]:
    """Retorna os limiares (top, bottom, left, right) para a janela de borda.

    A espessura e a fracao `frac` do menor lado, com minimo de 1 pixel.
    """
    t = max(1, int(round(min(height, width) * frac)))
    return t, height - t, t, width - t


def intensity_stats(arr: np.ndarray) -> dict[str, float]:
    """Estatisticas de intensidade da imagem: media, std, p05/p95, IQR e faixa dinamica P90."""
    flat = arr.astype(np.float32).ravel()
    p05 = float(np.percentile(flat, 5))
    p95 = float(np.percentile(flat, 95))
    q1, q3 = np.percentile(flat, [25, 75])
    return {
        "mean": float(np.mean(flat)),
        "std": float(np.std(flat)),
        "min": float(np.min(flat)),
        "max": float(np.max(flat)),
        "p05": p05,
        "p95": p95,
        "iqr": float(q3 - q1),
        "dynamic_range_p90": float(p95 - p05),
    }


def constant_border_sd(arr: np.ndarray) -> dict[str, float]:
    """Compara a borda 4% externa vs a regiao central.

    Baixo desvio padrao na borda -> sinal de moldura / artefato constante.
    """
    h, w = arr.shape[:2]
    t, b, l, r = border_fraction(h, w)
    borders = np.concatenate(
        [
            arr[:t, :].ravel(),
            arr[b:, :].ravel(),
            arr[:, :l].ravel(),
            arr[:, r:].ravel(),
        ]
    ).astype(np.float32)
    center = arr[t:b, l:r].astype(np.float32)
    return {
        "border_mean": float(np.mean(borders)),
        "border_sd": float(np.std(borders)),
        "center_mean": float(np.mean(center)),
        "center_sd": float(np.std(center)),
    }


def edge_density(arr: np.ndarray) -> float:
    """Fracao de pixels com magnitude Sobel >= percentil 90 do conjunto."""
    sobel_x = cv2.Sobel(arr, cv2.CV_32F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(arr, cv2.CV_32F, 0, 1, ksize=3)
    magnitude = cv2.magnitude(sobel_x, sobel_y)
    if magnitude.size == 0:
        return 0.0
    thr = np.percentile(magnitude, 90)
    return float(np.mean(magnitude >= thr))


def sobel_dominant_horizontal(arr: np.ndarray) -> float:
    """Fracao da magnitude de gradiente horizontal vs total.

    Detecta padroes horizontais, como faixas de digitalizacao / artefatos lineares.
    """
    sobel_x = cv2.Sobel(arr, cv2.CV_32F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(arr, cv2.CV_32F, 0, 1, ksize=3)
    mag_x = float(np.mean(np.abs(sobel_x)))
    mag_y = float(np.mean(np.abs(sobel_y)))
    total = mag_x + mag_y
    if total <= 0:
        return 0.0
    return float(mag_x / total)


def lesion_stats(mask: np.ndarray | None) -> dict[str, float | int]:
    """Extrai area, fracao e bbox da mascara binaria (0/1)."""
    result = {
        "tumor_mask_pixels": 0,
        "tumor_mask_fraction": 0.0,
        "tumor_bbox_h": 0,
        "tumor_bbox_w": 0,
    }
    if mask is None or not np.any(mask):
        return result
    ys, xs = np.where(mask > 0)
    area = int(len(ys))
    h = int(ys.max() - ys.min() + 1) if len(ys) else 0
    w = int(xs.max() - xs.min() + 1) if len(xs) else 0
    result["tumor_mask_pixels"] = area
    result["tumor_mask_fraction"] = float(area / float(mask.size))
    result["tumor_bbox_h"] = h
    result["tumor_bbox_w"] = w
    return result


def quality_row(
    *,
    dataset: str,
    case_id: str,
    image_id: str,
    image_file: str,
    image_rel_path: str,
    image_root: Path,
    tumor_mask_file: str = "",
    tumor_mask_rel_path: str = "",
    tumor_mask_root: Path | None = None,
    target_malignant: str = "",
    extra: dict | None = None,
) -> dict:
    """Gera 1 linha de metricas e flags de qualidade para uma (imagem, mascara).

    Passo a passo:
      1. Inicializa todas as colunas default (0, NaN, False).
      2. Tenta carregar a imagem em escala de cinza; em erro -> flags missing e corrupt.
      3. Se imagem ok: mede dimensoes, estatisticas de intensidade, borda vs centro,
         densidade de gradiente e 3 flags (borda constante, baixo contraste, centro com baixo std).
      4. Tenta carregar a mascara; em erro -> flags missing/corrupt; se dimensoes divergem -> corrupt.
      5. Calcula metricas da lesao e flags: mascara vazia, tumor muito pequeno, tumor muito grande.
      6. Consolida `quality_any_flag` = True se pelo menos 1 flag ocorreu.
    """
    image_abs = image_root / image_file if image_file else None
    tumor_mask_root = tumor_mask_root if tumor_mask_root is not None else image_root
    tumor_mask_abs = (
        tumor_mask_root / tumor_mask_file
        if tumor_mask_file and tumor_mask_root
        else None
    )

    row: dict = {
        "dataset": dataset,
        "case_id": str(case_id),
        "image_id": str(image_id),
        "image_file": image_file,
        "image_exists": bool(image_abs and image_abs.exists()),
        "tumor_mask_file": tumor_mask_file,
        "tumor_mask_exists": bool(tumor_mask_abs and tumor_mask_abs.exists()),
        "image_path": image_rel_path,
        "tumor_mask_path": tumor_mask_rel_path,
        "target_malignant": target_malignant,
        "width_px": 0,
        "height_px": 0,
        "aspect_ratio": float("nan"),
        "channels": 0,
        "image_mean": float("nan"),
        "image_std": float("nan"),
        "image_min": float("nan"),
        "image_max": float("nan"),
        "image_p05": float("nan"),
        "image_p95": float("nan"),
        "image_iqr": float("nan"),
        "image_dynamic_range_p90": float("nan"),
        "border_mean": float("nan"),
        "border_sd": float("nan"),
        "center_mean": float("nan"),
        "center_sd": float("nan"),
        "edge_density_p90": float("nan"),
        "sobel_horiz_frac": float("nan"),
        "tumor_mask_pixels": 0,
        "tumor_mask_fraction": 0.0,
        "tumor_bbox_h": 0,
        "tumor_bbox_w": 0,
        "flag_missing_image": False,
        "flag_missing_mask": False,
        "flag_corrupt_image": False,
        "flag_corrupt_mask": False,
        "flag_mask_empty": False,
        "flag_tumor_tiny": False,
        "flag_tumor_huge": False,
        "flag_image_constant_border": False,
        "flag_image_low_contrast": False,
        "flag_image_center_low_std": False,
        "quality_any_flag": False,
    }
    if extra:
        row.update(extra)

    image_arr = None
    if row["image_exists"]:
        image_arr = load_grayscale(image_abs)
        if image_arr is None:
            # imagem existe mas nao abre -> marcada como missing + corrupt
            row["flag_missing_image"] = True
            row["flag_corrupt_image"] = True
        else:
            h, w = image_arr.shape[:2]
            row["width_px"] = int(w)
            row["height_px"] = int(h)
            row["aspect_ratio"] = float(h / w) if w else float("nan")
            row["channels"] = 1
            stats = intensity_stats(image_arr)
            for k, v in stats.items():
                row[f"image_{k}"] = float(v)
            border = constant_border_sd(image_arr)
            for k, v in border.items():
                row[k] = float(v)
            row["edge_density_p90"] = edge_density(image_arr)
            row["sobel_horiz_frac"] = sobel_dominant_horizontal(image_arr)
            # flags de artefato visual baseadas em thresholds
            if border["border_sd"] < ARTIFACT_BORDER_SD:
                row["flag_image_constant_border"] = True
            if stats["iqr"] < ARTIFACT_LOW_CONTRAST_IQR:
                row["flag_image_low_contrast"] = True
            if border["center_sd"] < ARTIFACT_BORDER_SD:
                row["flag_image_center_low_std"] = True
    else:
        row["flag_missing_image"] = True

    mask_arr = None
    if tumor_mask_file:
        if row["tumor_mask_exists"]:
            mask_arr = load_mask(tumor_mask_abs)
            if mask_arr is None:
                row["flag_missing_mask"] = True
                row["flag_corrupt_mask"] = True
            else:
                mask_h, mask_w = mask_arr.shape[:2]
                if mask_h != row["height_px"] or mask_w != row["width_px"]:
                    row["flag_corrupt_mask"] = True
                ls = lesion_stats(mask_arr)
                for k, v in ls.items():
                    row[k] = v
                if row["tumor_mask_pixels"] <= ARTIFACT_EMPTY_MASK_THRESHOLD:
                    row["flag_mask_empty"] = True
                if (
                    not row["flag_mask_empty"]
                    and row["tumor_mask_fraction"] < ARTIFACT_SMALL_TUMOR_FRAC
                ):
                    row["flag_tumor_tiny"] = True
                if row["tumor_mask_fraction"] > ARTIFACT_LARGE_TUMOR_FRAC:
                    row["flag_tumor_huge"] = True
        else:
            row["flag_missing_mask"] = True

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
    ]
    row["quality_any_flag"] = bool(any(row[col] for col in flag_cols))
    return row


def quality_row_safe(
    dataset: str,
    case_id: object,
    image_id: object,
    image_file: str,
    image_root: Path,
    image_rel_path: str,
    tumor_mask_file: str,
    tumor_mask_root: Path | None,
    tumor_mask_rel_path: str,
    target_malignant: int,
    extra: dict | None = None,
) -> dict:
    """Wrapper seguro de `quality_row`: qualquer erro -> marca flag_corrupt e continua.

    Evita que UMA imagem com problema (ex.: IO corrompido, erro no OpenCV, path
    invalido, drive lento, timeout) interrompa todo o lote. Retorna a row
    preenchida com NaNs e as flags de corrupt ativadas em caso de erro inesperado.
    """
    try:
        return quality_row(
            dataset=dataset,
            case_id=case_id,
            image_id=image_id,
            image_file=image_file,
            image_root=image_root,
            image_rel_path=image_rel_path,
            tumor_mask_file=tumor_mask_file,
            tumor_mask_root=tumor_mask_root,
            tumor_mask_rel_path=tumor_mask_rel_path,
            target_malignant=target_malignant,
            extra=extra,
        )
    except Exception as exc:
        print(
            f"[ERRO] quality_row falhou em image_id={image_id} "
            f"(image_file={image_file}, mask_file={tumor_mask_file}): "
            f"{type(exc).__name__}: {exc}"
        )
        # Retorna uma row "quebrada" mas que mantem o schema de colunas (nao
        # quebra a concatenacao posterior).
        row_template = {
            "dataset": dataset,
            "case_id": str(case_id),
            "image_id": str(image_id),
            "image_file": image_file,
            "image_exists": False,
            "tumor_mask_file": tumor_mask_file,
            "tumor_mask_exists": False,
            "image_path": image_rel_path,
            "tumor_mask_path": tumor_mask_rel_path,
            "target_malignant": target_malignant,
            "width_px": 0,
            "height_px": 0,
            "aspect_ratio": float("nan"),
            "channels": 0,
            "image_mean": float("nan"),
            "image_std": float("nan"),
            "image_min": float("nan"),
            "image_max": float("nan"),
            "image_p05": float("nan"),
            "image_p95": float("nan"),
            "image_iqr": float("nan"),
            "image_dynamic_range_p90": float("nan"),
            "border_mean": float("nan"),
            "border_sd": float("nan"),
            "center_mean": float("nan"),
            "center_sd": float("nan"),
            "edge_density_p90": float("nan"),
            "sobel_horiz_frac": float("nan"),
            "tumor_mask_pixels": 0,
            "tumor_mask_fraction": 0.0,
            "tumor_bbox_h": 0,
            "tumor_bbox_w": 0,
            "flag_missing_image": False,
            "flag_missing_mask": False,
            "flag_corrupt_image": True,
            "flag_corrupt_mask": False,
            "flag_mask_empty": False,
            "flag_tumor_tiny": False,
            "flag_tumor_huge": False,
            "flag_image_constant_border": False,
            "flag_image_low_contrast": False,
            "flag_image_center_low_std": False,
            "quality_any_flag": True,
        }
        if extra:
            # Mantem as colunas extras (ex.: birads, kfold_*) sem quebrar schema.
            for k, v in extra.items():
                if k not in row_template:
                    row_template[k] = v
        return row_template


def summarize_flags(quality: pd.DataFrame) -> pd.DataFrame:
    """Resume cada flag: contagem e fracao no dataset."""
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
    rows = []
    total = len(quality)
    for col in flag_cols:
        count = int(quality[col].astype(bool).sum()) if total else 0
        rows.append(
            {
                "flag": col,
                "count": count,
                "fraction": float(count / total) if total else 0.0,
            }
        )
    return pd.DataFrame(rows)


def plot_continuous(
    frame: pd.DataFrame,
    col: str,
    out: Path,
    title: str,
    hue: str | None = None,
) -> None:
    """Histograma de uma variavel numerica; opcionalmente separada por `hue`."""
    if frame.empty or col not in frame.columns:
        return
    ensure_dir(out.parent)
    data = frame[[col] + ([hue] if hue else [])].dropna()
    if data.empty:
        return
    fig, ax = plt.subplots(figsize=(8, 4))
    if hue and hue in data.columns:
        sns.histplot(data=data, x=col, hue=hue, bins=30, ax=ax, element="step")
    else:
        sns.histplot(data=data, x=col, bins=30, ax=ax, color="#4c72b0")
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def plot_flag_counts(summary: pd.DataFrame, out: Path, title: str) -> None:
    """Grafico de barras com a fracao de cada flag (apenas flags com count > 0)."""
    if summary.empty:
        return
    ensure_dir(out.parent)
    display = summary.copy()
    display = display[display["count"] > 0].sort_values("count", ascending=False)
    if display.empty:
        return
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(display["flag"], display["fraction"], color="#dd8452")
    for i, row in enumerate(display.itertuples(index=False)):
        ax.text(
            i,
            row.fraction,
            f"{row.count}\n({row.fraction:.1%})",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylim(0, max(1.0, display["fraction"].max() * 1.3))
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.set_title(title)
    ax.set_ylabel("Fracao de imagens")
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def write_text_report(path: Path, title: str, blocks: list[tuple[str, object]]) -> None:
    """Salva relatorio textual com secoes (titulo + tabela ou texto)."""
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
