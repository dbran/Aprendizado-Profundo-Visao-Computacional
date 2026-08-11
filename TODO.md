# Tarefas do projeto

## BUS-BRA

- [x] Inspecionar qualidade dos metadados (valores faltantes, duplicatas, faixa BI-RADS, rótulos de patologia)
- [x] Definir regras de validação (esquema do dataset + normalização de campos + flags de folds + verificações de existência de arquivos)
- [x] Revisar linhas sinalizadas (linhas com caminhos de imagem/mascara faltantes ou inválidos são excluídas de `*_valid_images.csv`)
- [x] Criar o dataset organizado (`bus_bra_organized.csv`, `bus_bra_tumor_only.csv`, `bus_bra_valid_images.csv`, `bus_bra_data_dictionary.csv`)
- [x] Criar o alvo binário derivado da patologia (`target_malignant`)
- [x] Análise exploratória 1c (BI-RADS × alvo; aparelho × alvo; lado × alvo; histologia × classificação; largura/altura por desfecho; relatório + tabelas + figuras)
- [x] Relatório de qualidade 1e (métricas de qualidade por imagem com `quality_utils.py`; 10 flags; relatórios + gráficos; resumo resolução/contraste/fração de lesão)
- [x] Pré-processamento 1f (crop por máscara + CLAHE + resize/pad 256 + normalização; imagens + máscaras + métricas + relatório)

## Breast-LesionsUSG

- [x] Repetir o mesmo fluxo de trabalho
- [x] Inspecionar qualidade dos metadados (inventário de colunas; flags `tumor_mask_exists`, `other_mask_exists`, `image_exists`, `age_missing`)
- [x] Definir regras de validação (esquema do dataset + normalização de nulos + campos de nível de linha)
- [x] Revisar linhas sinalizadas (4 linhas `normal` excluídas de `*_tumor_only.csv`)
- [x] Criar o dataset organizado (`breast_lesions_usg_organized.csv`, `breast_lesions_usg_tumor_only.csv`, `breast_lesions_usg_valid_images.csv`, `breast_lesions_usg_data_dictionary.csv`)
- [x] Criar o alvo binário derivado da patologia (`target_malignant`)
- [x] Análise exploratória 1c (BI-RADS × alvo; descritores BI-RADS × alvo; interpretação/diagnóstico × classificação; idade/tamanho_pixel por desfecho; relatório + tabelas + figuras)
- [x] Relatório de qualidade 1e (qualidade por imagem com `quality_utils.py`; 10 flags; relatórios + gráficos + resumo resolução/contraste/fração de tumor)
- [x] Pré-processamento 1f (crop por máscara + CLAHE + resize/pad 256 + normalização; imagens + máscaras + métricas + relatório)

## Conjunto (ambos os bancos)

- [x] Criar base unificada organizada (`trabalho_dados_organizados.csv`)
- [x] Criar base unificada só com tumor (`trabalho_dados_tumor_only.csv`)
- [x] Criar base unificada de imagens válidas (`trabalho_dados_valid_images.csv`)
- [x] Análise exploratória 1c (BI-RADS harmonizado × alvo; dataset × alvo; largura/altura por dataset; relatórios e figuras combinados)
- [x] Relatório de qualidade 1e (resumo combinado; qualidade combinada por imagem; gráficos por dataset)
- [x] Pré-processamento 1f (métricas combinadas + relatórios + histogramas antes/depois)

## Infraestrutura e Reprodutibilidade (adicional, concluído)

- [x] Centralizar utilitários em 4 módulos reutilizáveis (`common_utils.py`, `eda_utils.py`, `quality_utils.py`, `preprocess_utils.py`)
- [x] Adicionar comentários em português e passo a passo (`# PASSO N`) em todos os scripts .py (4 utils + 11 executáveis) com docstrings em todas as funções públicas
- [x] Criar passo a passo para Google Colab (`passo_a_passo_colab.md` com estrutura Drive, ordem correta de execução, células de verificação de artefatos e checklist final)
- [x] Estruturar `.gitignore` em 5 blocos: dados brutos BUSBRA/Breast-Lesion, artefatos gerados processed/preprocessed/reports, cache Python __pycache__ e ambientes virtuais, arquivos sistema e IDE, temporários e logs. Manter versionamento apenas de scripts/*.py e arquivos .md
- [x] Unificador de CSVs (`organizar_breast_lesions.py` PASSO 6 + fallback em `eda_combined.py`) para geração automática dos arquivos `trabalho_dados_*_tumor_only.csv` combinados
- [x] Robustez Colab: wrapper `quality_row_safe` em quality_utils.py (captura erro de IO/imagem corrompida, registra image_id em log e não quebra o lote de 2127 imagens) + contadores de progresso a cada 100/50 imagens
- [x] Documentação de apoio à apresentação: `roteiro_apresentacao_pipeline.md` (5 blocos de fala + FAQ com 7 perguntas) e `slides_apresentacao_pipeline.md` (13 slides Marp com 3 figuras reais dos relatórios)

---

## Item 2 — Levantamento e organização de trabalhos similares da literatura (concluído ✅)

### 2.1 Bases oficiais dos bancos utilizados

- [x] Artigo dataset BUS-BRA (Gómez-Flores et al., Medical Physics 2024, DOI 10.1002/mp.16812) — com baselines oficiais ResNet18/50, folds 5/10 padronizados e 1.875 lesões
- [x] Artigo dataset Breast-LesionsUSG (Pawłowska et al., Sci Data 2024, DOI 10.1038/s41597-024-02984-z) — 252 lesões, descritores clínicos detalhados e máscaras `_tumor.png`
- [x] Terceiro banco recente como referência comparativa: BUS-UCLM (Vallez et al., Sci Data 2025, DOI 10.1038/s41597-025-04562-3, 264 lesões)

### 2.2 Trabalhos correlatos 2024–2026 (pós-revisão de Virmani 2022)

- [x] Bianconi et al. (Ultrasonic Imaging, 2025/08) — 19 famílias de features + ensemble product/sum rule no **mesmo Breast-LesionsUSG n=252** (ACC 87,5% ensemble)
- [x] Wen et al. (Front Oncol, 2025) — DenseNet121 > ResNet50 > EffB0 > ViT para classificação binária SEM ROI (AUC 0,93 teste)
- [x] Koshy et al. (Front AI, 2026/01) — HED-Net: EffB7+Dense121+ConvNeXT+XGB+SoftVote, ACC 90,5% e AUC 96,2% BUS-UCLM
- [x] Wei et al. (Int J Multiphysics 2024) — ViT-B/16 + CLAHE → ACC 94,57% BI-RADS multinomial (justifica uso CLAHE 1f)
- [x] Ye et al. (QIMS 2025/12) — Modelo multimodal LightGBM (DL+Radiômica+Clínicos) AUC 0,861 validação externa para BI-RADS 4A

### 2.3 Revisões sistemáticas e diretrizes clínicas de referência

- [x] Revisão Virmani & Agarwal 2022 (ACME 2022) — 60+ trabalhos até 2021 (survey de handcrafted→CNN)
- [x] Diretriz ACR BI-RADS 5ª edição 2013 — léxico BI-RADS e faixas de malignidade (harmonização 4a/4b/4c→4)

### 2.4 Artefatos e entregáveis

- [x] Centralização de referências em Python (`scripts/referencias_bibliograficas.py`): 9 refs cadastradas com campos ABNT, DOI, PMID, ano, autores, resultados-chave, BUSCA_POR_TEMA por assunto e 2 funções utilitárias de impressão ordenada (ABNT e tabela datasets)
- [x] Texto acadêmico estruturado (`simulados/item2_levantamento_literatura.md`): 7 seções (Intro, 2 bancos oficiais, 5 trabalhos correlatos, tabela comparativa, **5 lacunas L1–L5**, 6 níveis de baselines recomendados para o Item 3, 10 refs ABNT)
- [x] Identificação de 5 lacunas da literatura preenchidas pelo nosso trabalho:
      - L1: primeiro estudo conjunto BUS-BRA + Breast-LesionsUSG (n=2.127)
      - L2: inspeção 10 flags de qualidade sistemática por imagem
      - L3: pipeline 4 passos (crop+CLAHE+resize+norm) com ΔIQR/Δmascara quantificados
      - L4: comparação arquiteturas modernas (DenseNet/EffB0/ViT) nos folds oficiais BUS-BRA
      - L5: baseline multimodal aberto usando dados clínicos do Breast em bancos públicos
- [x] Recomendação de 6 níveis de baseline para o Item 3 (SVM/RF handcrafted → DenseNet121 → EffB0 → ViT → Ensemble → LightGBM multimodal)

---

## Item 3 — Modelos de classificação binária benigno/maligno (próximo passo)

### 3.1 Baselines recomendados pela literatura (ordem de execução)

- [ ] Baseline 1 — Classificadores rasos (SVM/RF) sobre features handcrafted: histograma+GLCM+HOG (comparar com baselines oficiais do Breast Pawłowska 2024)
- [ ] Baseline 2 — DenseNet121 com Transfer Learning da ImageNet (melhor CNN individual segundo Wen 2025 e Koshy 2026) **rodar primeiro**
- [ ] Baseline 3 — EfficientNet-B0 com Transfer Learning da ImageNet (CNN leve, Bianconi 2025; comparar custo-benefício)
- [ ] Baseline 4 — Vision Transformer ViT-B/16 + TL da ImageNet com pré-proc CLAHE (Wei 2024, ACC 94,57% BI-RADS)
- [ ] Baseline 5 (Opcional) — Soft-Voting Ensemble Dense121+EffB0 + fusão XGBoost (estilo HED-Net de Koshy 2026)
- [ ] Baseline 6 (Opcional) — LightGBM multimodal: features CNN + BI-RADS + idade + descritores clínicos do Breast (Ye 2025)

### 3.2 Protocolo experimental

- [ ] BUS-BRA: usar folds 5 e 10 OFICIAIS (comparar com baselines ResNet18/50 do artigo de Gómez-Flores 2024)
- [ ] Breast-LesionsUSG: 3-fold estratificado igual a Bianconi 2025 para permitir comparação direta com 87,5% ACC do ensemble
- [ ] Base combinada (2.127 lesões): divisão 70/15/15 estratificada por dataset e alvo + repetição com 5 seeds
- [ ] Métricas obrigatórias por baseline: ACC, balanced-ACC, AUC-ROC, precisão, revocação, F1-score, matriz de confusão e (se possível) curva ROC
- [ ] Pré-proc: usar imagens e máscaras de `data/preprocessed/*/images` e `data/preprocessed/*/masks` (256×256 já prontas)
- [ ] Interpretabilidade: Grad-CAM ou Score-CAM nas 4 arquiteturas para confirmar foco na região do nódulo (conferir Wen 2025)

### 3.3 Entregáveis esperados

- [ ] CSV com tabela comparativa de todos os baselines × métricas (3 datasets: BUS-BRA / Breast / Conjunto)
- [ ] Figuras: curvas ROC por baseline, matrizes de confusão, exemplos Grad-CAM
- [ ] Atualização do texto `simulados/item2_levantamento_literatura.md` com os resultados experimentais
- [ ] Anexar tabela no relatório Word final do trabalho