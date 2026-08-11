"""
Modulo utilitario para a Tarefa 1f - Pre-processamento de imagens e mascaras.

Servicos fornecidos:
1. Carregamento e salvamento de imagens/mascaras (uint8, escala de cinza).
2. Pipeline completo por imagem: crop quadrado em torno da mascara com margem,
   CLAHE, resize + padding quadrado (256x256) e normalizacao 0-255.
3. Calculo de metricas antes/depois (intensidade, fracao de mascara, bbox).
4. Consolidacao de metricas, histogramas comparativos e relatorio em texto.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")

DEFAULT_CROP_MARGIN = 0.15   # Margem fracionaria em torno da maior dimensao da lesao.
DEFAULT_CLAHE_CLIP = 2.0     # Limite de clip do CLAHE (contraste adaptativo).
DEFAULT_CLAHE_TILE = 8       # Grade 8x8 do CLAHE.
DEFAULT_SIZE = 256           # Tamanho alvo (quadrado) apos resize.
PAD_VALUE = 0                # Padding para imagem (preto).
MASK_PAD_VALUE = 0           # Padding para mascara (fundo).


@dataclass(frozen=True)
class PreprocessConfig:
    """
    Configuracao do pipeline de pre-processamento (1f).

    Parametros:
        crop_with_mask – se True, realiza o crop quadrado centrado na mascara.
        crop_square_margin – margem extra em funcao do lado do bbox.
        use_clahe – se True, aplica CLAHE apos o crop.
        clahe_clip_limit – limite de realce do CLAHE.
        clahe_tile_grid_size – grade de tiles do CLAHE (altura x largura).
        target_size – tamanho quadrado alvo em pixels.
        normalize – se True, normaliza a imagem resultante em 0-255.
        dataset – rotulo do dataset para relatorios.
    """
    crop_with_mask: bool = True
    crop_square_margin: float = DEFAULT_CROP_MARGIN
    use_clahe: bool = True
    clahe_clip_limit: float = DEFAULT_CLAHE_CLIP
    clahe_tile_grid_size: tuple[int, int] = (DEFAULT_CLAHE_TILE, DEFAULT_CLAHE_TILE)
    target_size: int = DEFAULT_SIZE
    normalize: bool = True
    dataset: str = ""


def ensure_dir(path: Path) -> Path:
    """
    Cria o diretorio (e pais) se nao existir. Retorna o proprio path.
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_grayscale(path: Path) -> np.ndarray | None:
    """
    Carrega uma imagem em escala de cinza (uint8). Retorna None em caso de falha.
    """
    if not path.exists():
        return None
    try:
        with Image.open(path) as img:
            return np.asarray(img.convert("L"), dtype=np.uint8)
    except Exception:
        return None


def load_mask(path: Path) -> np.ndarray | None:
    """
    Carrega uma mascara e binariza (>127 -> 1, senao 0) em uint8.
    """
    arr = load_grayscale(path)
    if arr is None:
        return None
    return (arr > 127).astype(np.uint8)


def save_image_uint8(arr: np.ndarray, path: Path) -> None:
    """
    Salva um array uint8 como imagem PNG em escala de cinza.
    """
    ensure_dir(path.parent)
    img = Image.fromarray(np.asarray(arr, dtype=np.uint8), mode="L")
    img.save(path)


def image_stats_uint8(arr: np.ndarray) -> dict[str, float]:
    """
    Calcula estatisticas de intensidade de uma imagem uint8.
    Retorna: mean, std, min, max, iqr (P75-P25) e dynamic_range_p90 (P95-P05).
    """
    a = arr.astype(np.float32)
    q1, q3 = np.percentile(a, [25, 75])
    p05, p95 = np.percentile(a, [5, 95])
    return {
        "mean": float(np.mean(a)),
        "std": float(np.std(a)),
        "min": float(np.min(a)),
        "max": float(np.max(a)),
        "iqr": float(q3 - q1),
        "dynamic_range_p90": float(p95 - p05),
    }


def mask_stats(mask: np.ndarray) -> dict[str, float | int]:
    """
    Calcula estatisticas da mascara binaria.
    Retorna numero de pixels, fracao em relacao a imagem e dimensoes do bbox.
    """
    if mask is None:
        return {
            "pixels": 0,
            "fraction": 0.0,
            "bbox_h": 0,
            "bbox_w": 0,
        }
    binary = (mask > 0).astype(np.uint8)
    ys, xs = np.where(binary > 0)
    if len(ys) == 0:
        return {
            "pixels": 0,
            "fraction": 0.0,
            "bbox_h": 0,
            "bbox_w": 0,
        }
    h = int(ys.max() - ys.min() + 1)
    w = int(xs.max() - xs.min() + 1)
    return {
        "pixels": int(len(ys)),
        "fraction": float(len(ys) / mask.size),
        "bbox_h": int(h),
        "bbox_w": int(w),
    }


def _mask_bbox(mask: np.ndarray) -> tuple[int, int, int, int]:
    """
    (Interno) Calcula o bbox da lesao na mascara binaria.
    Retorna (y0, y1, x0, x1).
    """
    ys, xs = np.where(mask > 0)
    if len(ys) == 0:
        return 0, mask.shape[0] - 1, 0, mask.shape[1] - 1
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    return y0, y1, x0, x1


def crop_with_margin_square(
    image: np.ndarray,
    mask: np.ndarray | None,
    margin_frac: float = DEFAULT_CROP_MARGIN,
) -> tuple[np.ndarray, np.ndarray | None, tuple[int, int, int, int]]:
    """
    Executa o PASSO 1 do pipeline: recorte quadrado centrado na lesao.

    1. Obtem o bbox da lesao e toma o lado maior.
    2. Adiciona uma margem em ambos os lados (margin_frac * lado).
    3. Expande para um quadrado centrado no centro da lesao.
    4. Se ultrapassar bordas da imagem, preenche com preto via copyMakeBorder.

    Retorna (imagem_crop, mascara_crop, (y0, y1, x0, x1) do crop original).
    """
    h, w = image.shape[:2]
    if mask is None or not np.any(mask):
        return image.copy(), mask.copy() if mask is not None else None, (0, h, 0, w)
    y0, y1, x0, x1 = _mask_bbox(mask)
    bh, bw = max(1, y1 - y0 + 1), max(1, x1 - x0 + 1)
    side = max(bh, bw)
    margin_y = int(round(side * margin_frac))
    margin_x = int(round(side * margin_frac))
    side_ext = side + 2 * max(margin_y, margin_x)
    cy = (y0 + y1) // 2
    cx = (x0 + x1) // 2
    y0_new = cy - side_ext // 2
    x0_new = cx - side_ext // 2
    y1_new = y0_new + side_ext
    x1_new = x0_new + side_ext
    y0_clip = max(0, y0_new)
    x0_clip = max(0, x0_new)
    y1_clip = min(h, y1_new)
    x1_clip = min(w, x1_new)
    if y0_clip >= y1_clip or x0_clip >= x1_clip:
        return image.copy(), mask.copy(), (0, h, 0, w)
    im_crop = image[y0_clip:y1_clip, x0_clip:x1_clip].copy()
    mask_crop = mask[y0_clip:y1_clip, x0_clip:x1_clip].copy() if mask is not None else None
    top = y0_clip - y0_new
    bottom = y1_new - y1_clip
    left = x0_clip - x0_new
    right = x1_new - x1_clip
    if any(v > 0 for v in (top, bottom, left, right)):
        im_crop = cv2.copyMakeBorder(
            im_crop, top, bottom, left, right, cv2.BORDER_CONSTANT, value=0
        )
        if mask_crop is not None:
            mask_crop = cv2.copyMakeBorder(
                mask_crop, top, bottom, left, right, cv2.BORDER_CONSTANT, value=0
            )
    return im_crop, mask_crop, (y0_clip, y1_clip, x0_clip, x1_clip)


def apply_clahe(image: np.ndarray, clip: float = DEFAULT_CLAHE_CLIP, tile: tuple[int, int] = (DEFAULT_CLAHE_TILE, DEFAULT_CLAHE_TILE)) -> np.ndarray:
    """
    PASSO 2 – Aplica CLAHE (Contrast Limited Adaptive Histogram Equalization).
    Clip limita o ganho em regioes de alto contraste; tiles = grade 8x8.
    """
    clahe = cv2.createCLAHE(clipLimit=float(clip), tileGridSize=tuple(int(v) for v in tile))
    return clahe.apply(image)


def resize_with_pad(image: np.ndarray, target: int, pad_value: int = PAD_VALUE) -> tuple[np.ndarray, tuple[int, int, int, int, float, float]]:
    """
    PASSO 3 – Redimensiona a imagem mantendo aspecto e centraliza com padding.
    Usa INTER_AREA na imagem (suaviza em diminuicoes).
    Retorna (imagem_quadrada, (top, bottom, left, right, sy, sx)).
    """
    h, w = image.shape[:2]
    if h == 0 or w == 0:
        return np.full((target, target), pad_value, dtype=np.uint8), (0, target, 0, target, 1.0, 1.0)
    scale = float(target) / float(max(h, w))
    new_h, new_w = max(1, int(round(h * scale))), max(1, int(round(w * scale)))
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    canvas = np.full((target, target), pad_value, dtype=np.uint8)
    top = (target - new_h) // 2
    bottom = target - new_h - top
    left = (target - new_w) // 2
    right = target - new_w - left
    canvas[top:top + new_h, left:left + new_w] = resized
    sy = new_h / float(h)
    sx = new_w / float(w)
    return canvas, (top, bottom, left, right, sy, sx)


def resize_mask_with_pad_params(
    mask: np.ndarray,
    target: int,
    params: tuple[int, int, int, int, float, float],
    pad_value: int = MASK_PAD_VALUE,
) -> np.ndarray:
    """
    Realiza o resize/pad da mascara com os mesmos parametros da imagem.
    Usa INTER_NEAREST para nao criar valores intermediarios na mascara.
    """
    h, w = mask.shape[:2]
    if h == 0 or w == 0:
        return np.full((target, target), pad_value, dtype=np.uint8)
    top, bottom, left, right, _, _ = params
    new_h = target - top - bottom
    new_w = target - left - right
    resized = cv2.resize(
        mask.astype(np.uint8),
        (max(1, new_w), max(1, new_h)),
        interpolation=cv2.INTER_NEAREST,
    )
    canvas = np.full((target, target), pad_value, dtype=np.uint8)
    canvas[top:top + new_h, left:left + new_w] = resized
    return canvas


def normalize_01_uint8(image: np.ndarray) -> np.ndarray:
    """
    PASSO 4 – Normaliza a imagem em [0, 255] por contraste min-max.
    Se a imagem for constante, retorna imagem nula.
    """
    a = image.astype(np.float32)
    mn = float(np.min(a))
    mx = float(np.max(a))
    if mx - mn <= 0:
        return np.zeros_like(image, dtype=np.uint8)
    out = (a - mn) / (mx - mn) * 255.0
    return np.clip(out, 0, 255).astype(np.uint8)


def preprocess_pair(
    image_src: Path,
    mask_src: Path | None,
    cfg: PreprocessConfig,
) -> dict[str, object]:
    """
    Executa o pipeline completo de pre-processamento para um par (imagem, mascara).

    Ordem dos passos:
        Passo 1. Crop quadrado centrado na lesao com margem.
        Passo 2. CLAHE (contraste adaptativo).
        Passo 3. Resize + padding para quadrado 256x256.
        Passo 4. Normalizacao 0-255 uint8.

    Retorna dicionario com: ok, original_*, preprocessed_*, crop_bbox, pad_params.
    """
    image = load_grayscale(image_src)
    mask = load_mask(mask_src) if mask_src and mask_src.exists() else None
    if image is None:
        return {"ok": False, "reason": "image_load_failed"}
    original_image = image.copy()
    original_mask = mask.copy() if mask is not None else None
    if cfg.crop_with_mask and mask is not None and np.any(mask):
        image, mask, bbox = crop_with_margin_square(
            image, mask, margin_frac=cfg.crop_square_margin
        )
    else:
        bbox = (0, image.shape[0], 0, image.shape[1])
    if cfg.use_clahe:
        image = apply_clahe(image, clip=cfg.clahe_clip_limit, tile=cfg.clahe_tile_grid_size)
    image, pad_params = resize_with_pad(image, target=cfg.target_size, pad_value=PAD_VALUE)
    if mask is not None:
        mask = resize_mask_with_pad_params(mask, target=cfg.target_size, params=pad_params)
        mask = (mask > 0).astype(np.uint8) * 255
    if cfg.normalize:
        image = normalize_01_uint8(image)
    return {
        "ok": True,
        "original_image": original_image,
        "original_mask": original_mask,
        "preprocessed_image": image,
        "preprocessed_mask": mask,
        "crop_bbox": bbox,
        "pad_params": pad_params,
    }


def write_outputs(
    *,
    dataset: str,
    image_id: str,
    image: np.ndarray,
    mask: np.ndarray | None,
    out_images: Path,
    out_masks: Path,
) -> tuple[str, str]:
    """
    Salva imagem e mascara pre-processadas como PNG.
    Retorna (rel_path_imagem, rel_path_mascara) relativos a raiz do projeto.
    """
    safe_id = "".join(c if c.isalnum() or c in ("-", "_", ".") else "_" for c in image_id)
    image_name = f"{safe_id}.png"
    mask_name = f"{safe_id}_mask.png"
    save_image_uint8(image, out_images / image_name)
    if mask is not None:
        save_image_uint8(mask, out_masks / mask_name)
    else:
        mask_name = ""
    image_rel = f"data/preprocessed/{dataset}/images/{image_name}"
    mask_rel = f"data/preprocessed/{dataset}/masks/{mask_name}" if mask_name else ""
    return image_rel, mask_rel


def summarize_metrics(metrics: pd.DataFrame, group_col: str | None) -> pd.DataFrame:
    """
    Resume as metricas do pre-processamento (media, mediana, dp).
    Se group_col for passado, agrupa por dataset; senao retorna resumo geral.
    """
    numeric = metrics.select_dtypes(include=[np.number])
    include = [c for c in numeric.columns if c not in ("kfold_5","kfold_10")]
    if group_col and group_col in metrics.columns:
        result = metrics.groupby(group_col)[include].agg(["mean", "median", "std"])
        result.columns = ["__".join(t) for t in result.columns.to_flat_index()]
        return result.reset_index()
    return pd.DataFrame(
        {
            "metric": include,
            "mean": [float(metrics[c].mean()) if len(metrics) else float("nan") for c in include],
            "median": [float(metrics[c].median()) if len(metrics) else float("nan") for c in include],
            "std": [float(metrics[c].std(ddof=0)) if len(metrics) else float("nan") for c in include],
        }
    )


def plot_hist_compare(
    metrics: pd.DataFrame,
    col_before: str,
    col_after: str,
    out: Path,
    title: str,
) -> None:
    """
    Gera histograma sobreposto comparando uma metrica antes vs depois do pipeline.
    """
    if metrics.empty:
        return
    ensure_dir(out.parent)
    fig, ax = plt.subplots(figsize=(8, 4))
    a = metrics[[col_before]].rename(columns={col_before: "value"}).assign(stage="before")
    b = metrics[[col_after]].rename(columns={col_after: "value"}).assign(stage="after")
    data = pd.concat([a, b], ignore_index=True).dropna()
    if data.empty:
        plt.close(fig)
        return
    sns.histplot(data=data, x="value", hue="stage", bins=30, element="step", ax=ax)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def write_text_report(path: Path, title: str, blocks: list[tuple[str, object]]) -> None:
    """
    Escreve um relatorio de texto com secoes (heading / payload).
    Payload DataFrame -> to_string; outros -> str.
    """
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
