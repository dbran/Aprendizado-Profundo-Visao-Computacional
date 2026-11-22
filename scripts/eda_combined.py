"""Script 1c - EDA bivariado conjunto (BUS-BRA + Breast-LesionsUSG).

Passo a passo:
  1. Carrega `trabalho_dados_tumor_only.csv` (base unificada). Se esse CSV
     NAO existir, monta automaticamente concatenando `bus_bra_tumor_only.csv`
     com `breast_lesions_usg_tumor_only.csv` (fallback robusto, salva o
     resultado em disco para rodadas futuras).
  2. Harmoniza BI-RADS (4a/4b/4c -> 4, etc.) para análise combinada.
  3. Balanceamento por dataset (1d).
  4. Qui-quadrado para dataset e BI-RADS harmonizado; Mann-Whitney para
     age_years / width / height.
  5. Gera gráficos: taxa de malignidade por dataset, por BI-RADS harmonizado,
     e boxplot de tamanho por dataset.
  6. Salva TXT consolidado e CSVs.
"""

from pathlib import Path
import sys

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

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
)

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "trabalho_dados_tumor_only.csv"
BUS_BRA_TUMOR_ONLY = PROJECT_ROOT / "data" / "processed" / "bus_bra_tumor_only.csv"
BREAST_TUMOR_ONLY = PROJECT_ROOT / "data" / "processed" / "breast_lesions_usg_tumor_only.csv"
OUT_DIR = ensure_dir(PROJECT_ROOT / "reports" / "eda" / "combined")


def build_combined_from_individual() -> pd.DataFrame:
    """Construi a base unificada a partir dos dois CSVs tumor_only individuais.

    Usado como fallback quando `trabalho_dados_tumor_only.csv` ainda não foi
    gerado (ex.: rodou os organizadores BUS-BRA + Breast mas não gerou o CSV
    unificado). A função usa a **UNIAO** das colunas (igual ao
    `concat_csv_preserve_common_cols` do organizador Breast), preservando
    colunas exclusivas de cada banco (width/height do BUS-BRA, age_years do
    Breast-LesionsUSG) para que a secao Associacoes continuas e o boxplot da
    EDA 1c do conjunto funcionem.

    Colunas que nao existem em um dos bancos sao preenchidas com NaN
    (preserva compatibilidade com Pandas e Mann-Whitney).
    """
    if not BUS_BRA_TUMOR_ONLY.exists() or not BREAST_TUMOR_ONLY.exists():
        raise FileNotFoundError(
            "Nao foi possivel montar a base unificada. Rode os dois scripts de "
            "organizacao primeiro: scripts/organizar_bus_bras.py e "
            "scripts/organizar_breast_lesions.py."
        )
    bus = pd.read_csv(BUS_BRA_TUMOR_ONLY)
    breast = pd.read_csv(BREAST_TUMOR_ONLY)

    # ===== CORRECAO BUG EDA CONJUNTO (width/height/age_years vazios) =====
    # UNIAO de colunas: todas as colunas de BUS-BRA + todas as colunas novas
    # do Breast (sem repetir). A ordem das colunas fica: colunas BUS-BRA
    # primeiro, depois colunas exclusivas do Breast.
    all_cols = list(bus.columns) + [c for c in breast.columns if c not in bus.columns]
    bus_union = bus.reindex(columns=all_cols)      # preenche NaN onde coluna nao existe no BUS
    breast_union = breast.reindex(columns=all_cols) # preenche NaN onde coluna nao existe no Breast
    combined = pd.concat([bus_union, breast_union], ignore_index=True)

    # ===== LOG DE VERIFICACAO (prova rapida que a uniao funcionou) =====
    cols_exclusivas_verificadas = ["width", "height", "age_years"]
    presentes = [c for c in cols_exclusivas_verificadas if c in combined.columns]
    n_por_coluna = {c: combined[c].notna().sum() for c in presentes}
    print(
        f"[INFO build_combined_from_individual] UNIAO de colunas OK. "
        f"Colunas exclusivas preservadas: {presentes}. "
        f"Valores nao-NaN por coluna exclusiva: {n_por_coluna}"
    )

    # Persiste como conveniencia, para rodadas futuras nao precisarem remontar.
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(DATA_PATH, index=False)
    print(f"[INFO] Base unificada montada e salva em: {DATA_PATH}")
    return combined


def harmonize_birads(series: pd.Series) -> pd.Series:
    """Harmoniza BI-RADS: remove sufixo a/b/c e converte para inteiro.

    Exemplos: "4a" -> 4, "5.0" -> 5, texto nao numerico -> NA.
    """
    def coerce(value):
        if pd.isna(value):
            return pd.NA
        text = str(value).strip().lower()
        if text.endswith("a") or text.endswith("b") or text.endswith("c"):
            text = text[:-1]
        try:
            return int(float(text))
        except Exception:
            return pd.NA

    return series.map(coerce)


def main() -> None:
    # PASSO 1: carrega a base unificada (2 datasets juntos).
    #   Se o arquivo combinado nao existir, tenta montar a partir dos dois
    #   CSVs individuais (salva em disco para rodadas futuras).
    if DATA_PATH.exists():
        df = load_csv(DATA_PATH)
    else:
        print(f"[INFO] {DATA_PATH} nao encontrado. Montando base a partir dos datasets individuais.")
        df = build_combined_from_individual()
    print(f"Combined tumor_only: {len(df)} linhas")
    print("Datasets:", df["dataset"].value_counts(dropna=False).to_dict())

    target = "target_malignant"
    # PASSO 2: cria coluna de BI-RADS inteiro harmonizada.
    df["birads_int"] = harmonize_birads(df["birads"])

    # PASSO 3: balanceamento por dataset (item 1d do checklist).
    overall = df.groupby("dataset")[target].value_counts(dropna=False).unstack(target).fillna(0)
    overall.columns = ["n_benign", "n_malignant"]
    overall = overall.reset_index()
    overall["n_total"] = overall["n_benign"] + overall["n_malignant"]
    overall["rate_malignant"] = overall["n_malignant"] / overall["n_total"]

    rates_dataset = overall.copy()
    rates_birads = crosstab_with_rates(df.assign(birads=df["birads_int"]), "birads", target)

    # PASSO 4: associações (categóricas + contínuas).
    cat_features = ["dataset", "birads_int"]
    cont_features = ["age_years", "width", "height"]

    cat_assoc_rows = [chi_square_assoc(df, f, target) for f in cat_features]
    cont_assoc_rows = []
    for feature in cont_features:
        if feature in df.columns:
            cont_assoc_rows.append(continuous_target_assoc(df, feature, target))

    cat_assoc = pd.DataFrame(cat_assoc_rows)
    cont_assoc = pd.DataFrame(cont_assoc_rows)

    ensure_dir(OUT_DIR)
    # PASSO 5: relatório texto consolidado.
    blocks: list[tuple[str, object]] = [
        ("Balanceamento por dataset", overall),
        ("Associacoes categoricas (chi-quadrado)", cat_assoc),
        ("Associacoes continuas (Mann-Whitney / AUC-like)", cont_assoc),
        ("Taxa de malignidade por BI-RADS (categorias harmonizadas)", rates_birads),
    ]
    save_text_report(
        OUT_DIR / "combined_eda_report.txt",
        "Combined BUS-BRA + Breast-LesionsUSG EDA (1c)",
        blocks,
    )

    # PASSO 6: gráficos principais do conjunto.
    plot_rate_bar(
        rates_dataset,
        "dataset",
        OUT_DIR / "rate_by_dataset.png",
        title="Conjunto: taxa de malignidade por dataset",
        rotate=None,
    )
    plot_rate_bar(
        rates_birads,
        "birads",
        OUT_DIR / "rate_by_birads.png",
        title="Conjunto: taxa de malignidade por BI-RADS (harmonizado)",
    )

    # PASSO 7: CSVs brutos.
    cat_assoc.to_csv(OUT_DIR / "associations_categorical.csv", index=False)
    cont_assoc.to_csv(OUT_DIR / "associations_continuous.csv", index=False)
    overall.to_csv(OUT_DIR / "balance_by_dataset.csv", index=False)
    rates_birads.to_csv(OUT_DIR / "rate_by_birads.csv", index=False)

    # PASSO 8: boxplot conjunto por dataset (apenas colunas que existem em ambos).
    #   Colunas de tamanho (width/height) podem estar presentes apenas no BUS-BRA
    #   (Breast-LesionsUSG nao as informa no XLSX clinico). Para evitar KeyError,
    #   filtramos apenas as colunas continuas que realmente existem no df combinado.
    size_cols_candidates = ["width", "height", "age_years"]
    size_cols = [c for c in size_cols_candidates if c in df.columns]
    if size_cols:
        plot_df = df[["dataset"] + size_cols].melt(
            id_vars="dataset", var_name="dim", value_name="value"
        )
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.boxplot(
            data=plot_df,
            x="dataset",
            y="value",
            hue="dim",
            ax=ax,
        )
        ax.set_title(f"Conjunto: distribuicao por dataset ({', '.join(size_cols)})")
        fig.tight_layout()
        fig.savefig(OUT_DIR / "box_size_by_dataset.png", dpi=180)
        plt.close(fig)
    else:
        print("[AVISO] Colunas de tamanho (width/height/age_years) ausentes na base unificada — pulando o boxplot por tamanho.")

    print(f"Relatorios salvos em: {OUT_DIR}")


if __name__ == "__main__":
    main()
