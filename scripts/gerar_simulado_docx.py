from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
from docx import Document


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "documentation"
OUTPUT_DOCX = OUTPUT_DIR / "documentation.docx"


def safe_read_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path)


def dataset_summary(df: pd.DataFrame | None) -> dict[str, int]:
    if df is None or df.empty:
        return {
            "rows": 0,
            "tumor": 0,
            "benign": 0,
            "malignant": 0,
            "normal": 0,
            "image_exists": 0,
            "mask_exists": 0,
        }

    return {
        "rows": int(len(df)),
        "tumor": int(df["has_tumor"].sum()) if "has_tumor" in df.columns else 0,
        "benign": int((df["classification"] == "benign").sum()) if "classification" in df.columns else 0,
        "malignant": int((df["classification"] == "malignant").sum()) if "classification" in df.columns else 0,
        "normal": int((df["classification"] == "normal").sum()) if "classification" in df.columns else 0,
        "image_exists": int(df["image_exists"].sum()) if "image_exists" in df.columns else 0,
        "mask_exists": int(df["tumor_mask_exists"].sum()) if "tumor_mask_exists" in df.columns else 0,
    }


def load_context() -> dict[str, object]:
    breast_df = safe_read_csv(PROCESSED_DIR / "breast_lesions_usg_organized.csv")
    breast_valid_df = safe_read_csv(PROCESSED_DIR / "breast_lesions_usg_valid_images.csv")
    bus_df = safe_read_csv(PROCESSED_DIR / "bus_bra_organized.csv")
    bus_valid_df = safe_read_csv(PROCESSED_DIR / "bus_bra_valid_images.csv")
    combined_df = safe_read_csv(PROCESSED_DIR / "trabalho_dados_organizados.csv")
    combined_valid_df = safe_read_csv(PROCESSED_DIR / "trabalho_dados_valid_images.csv")

    return {
        "breast": dataset_summary(breast_df),
        "breast_valid": 0 if breast_valid_df is None else int(len(breast_valid_df)),
        "bus": dataset_summary(bus_df),
        "bus_valid": 0 if bus_valid_df is None else int(len(bus_valid_df)),
        "combined": dataset_summary(combined_df),
        "combined_valid": 0 if combined_valid_df is None else int(len(combined_valid_df)),
        "processed_files": sorted(path.name for path in PROCESSED_DIR.glob("*.csv")),
    }


def add_bullet(doc: Document, text: str) -> None:
    doc.add_paragraph(text, style="List Bullet")


def build_doc(context: dict[str, object]) -> Document:
    breast = context["breast"]
    bus = context["bus"]
    combined = context["combined"]

    doc = Document()
    doc.add_heading("Documentation - Organização dos Dados do Trabalho", level=0)
    doc.add_paragraph(f"Data de atualização: {date.today().isoformat()}")

    doc.add_heading("Objetivo do trabalho", level=1)
    doc.add_paragraph(
        "Desenvolver modelos binários para determinação da malignidade de tumores "
        "a partir de imagens de ultrassom de mama usando os bancos BUS-BRA e Breast-LesionsUSG."
    )

    doc.add_heading("O que foi implementado", level=1)
    add_bullet(doc, "Leitura e padronização de metadados dos dois bancos em formato tabular único.")
    add_bullet(doc, "Mapeamento entre metadados e arquivos reais de imagens e máscaras em disco.")
    add_bullet(doc, "Criação de arquivos CSV por banco e de uma base unificada.")
    add_bullet(doc, "Geração de arquivos específicos com casos com tumor e com imagens válidas.")
    add_bullet(doc, "Integração do BUS-BRA com bus_data.csv, 5-fold-cv.csv e 10-fold-cv.csv.")
    add_bullet(doc, "Identificação e exclusão lógica de casos sem tumor do Breast-LesionsUSG.")

    doc.add_heading("Scripts principais", level=1)
    add_bullet(doc, "scripts/organizar_breast_lesions_usg.py: primeira organização do arquivo clínico do Breast-LesionsUSG.")
    add_bullet(doc, "scripts/organizar_dados_trabalho.py: pipeline consolidado para os dois bancos.")
    add_bullet(doc, "scripts/gerar_simulado_docx.py: gerador deste documento documentation.docx.")

    doc.add_heading("Localização atual dos dados brutos", level=1)
    add_bullet(doc, "BUS-BRA: data/BUSBRA/")
    add_bullet(doc, "Breast-LesionsUSG: data/Breast-Lesion/")

    doc.add_heading("Critério usado para imagem válida", level=1)
    add_bullet(doc, "has_tumor == True")
    add_bullet(doc, "image_exists == True")
    add_bullet(doc, "tumor_mask_exists == True")

    doc.add_heading("Resumo - Breast-LesionsUSG", level=1)
    doc.add_paragraph(f"Total de casos organizados: {breast['rows']}")
    doc.add_paragraph(f"Casos com tumor: {breast['tumor']}")
    doc.add_paragraph(f"Benignos: {breast['benign']}")
    doc.add_paragraph(f"Malignos: {breast['malignant']}")
    doc.add_paragraph(f"Normais: {breast['normal']}")
    doc.add_paragraph(f"Imagens localizadas: {breast['image_exists']}")
    doc.add_paragraph(f"Máscaras tumorais localizadas: {breast['mask_exists']}")
    doc.add_paragraph(f"Imagens válidas finais: {context['breast_valid']}")

    doc.add_heading("Resumo - BUS-BRA", level=1)
    doc.add_paragraph(f"Total de casos organizados: {bus['rows']}")
    doc.add_paragraph(f"Casos com tumor: {bus['tumor']}")
    doc.add_paragraph(f"Benignos: {bus['benign']}")
    doc.add_paragraph(f"Malignos: {bus['malignant']}")
    doc.add_paragraph(f"Normais: {bus['normal']}")
    doc.add_paragraph(f"Imagens localizadas: {bus['image_exists']}")
    doc.add_paragraph(f"Máscaras tumorais localizadas: {bus['mask_exists']}")
    doc.add_paragraph(f"Imagens válidas finais: {context['bus_valid']}")

    doc.add_heading("Resumo - Base unificada", level=1)
    doc.add_paragraph(f"Total de linhas: {combined['rows']}")
    doc.add_paragraph(f"Total com tumor: {combined['tumor']}")
    doc.add_paragraph(f"Total de imagens válidas: {context['combined_valid']}")

    doc.add_heading("Arquivos processados gerados", level=1)
    for file_name in context["processed_files"]:
        add_bullet(doc, f"data/processed/{file_name}")

    doc.add_heading("Arquivos mais importantes para treino", level=1)
    add_bullet(doc, "data/processed/breast_lesions_usg_valid_images.csv")
    add_bullet(doc, "data/processed/bus_bra_valid_images.csv")
    add_bullet(doc, "data/processed/trabalho_dados_valid_images.csv")

    doc.add_heading("Como reproduzir", level=1)
    add_bullet(doc, "source .venv/bin/activate")
    add_bullet(doc, "python scripts/organizar_dados_trabalho.py")
    add_bullet(doc, "python scripts/gerar_simulado_docx.py")

    doc.add_heading("Observações", level=1)
    add_bullet(doc, "O Breast-LesionsUSG contém 4 casos normais, que ficam fora do arquivo de imagens válidas.")
    add_bullet(doc, "O BUS-BRA não possui casos normais nesta versão usada no projeto; todos os 1875 registros possuem imagem e máscara.")
    add_bullet(doc, "O arquivo documentation.docx serve como documentação resumida do estado atual do projeto.")

    return doc


def main() -> None:
    context = load_context()
    doc = build_doc(context)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_DOCX)
    print(f"Gerado: {OUTPUT_DOCX}")


if __name__ == "__main__":
    main()
