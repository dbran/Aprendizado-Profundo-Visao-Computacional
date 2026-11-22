# Tarefas do projeto

> **Situação em 22/10/2026 — entrega final: ~~12/11~~ 19/11/2026 (adiada em 05/11).**
> As seções a partir de "Histórico" mais abaixo são da 1ª versão do trabalho (agosto) e estão
> **desatualizadas** (o plano antigo do item 3 não é o que foi feito). Valem as seções abaixo.

## A) O que falta do trabalho

### ⭐ Treinar a explicação para a professora (semana de 26/10 a 01/11)
- [ ] Ler a versão de bolso `resumo_bolso_itens_3_a_7.md` (1 página, para estudar e apresentar); o `resumo_itens_3_a_7.md` fica como consulta completa
- [ ] Responder em voz alta as **20 perguntas de treino** do final do `resumo_itens_3_a_7.md`, sem olhar o texto
- [ ] Fazer uma sessão de treino com o Claude (ele faz as perguntas como se fosse a professora)
- [ ] Anotar as perguntas em que travou e revisar só essas antes de 19/11

### Item 5 — Explicabilidade (parcial)
- [x] Grad-CAM do 3a e do 3f, fold 1 (`grad_cam.py` → `resultados/graficos/gradcam_3a_3f.png`)
- [x] Decidido (24/10): entra no artigo com a figura como **exemplos** e a medida quantitativa como **limitação**
      (fold 1, 376 imagens: atenção dentro da lesão = área da lesão nos dois modelos → nenhum foca na lesão além do acaso)
- [x] Figura refeita com cards e VP/VN/FP/FN de cada modelo (`grad_cam.py`)
- [ ] (Opcional) gerar para mais folds

### Item 6 — Avaliar os modelos frente a outras variáveis (FEITO em 25/10 — `trabalho_itens_6_7.ipynb`; sem retreino, usa os `.pkl` de previsões)
> Atenção: a seção 2.4 do `relatorio_treinos_parte3.md` usa o BI-RADS como **entrada** do modelo (isso é o item 3d / modelo 3g).
> O item 6 é outra pergunta: **em que tipo de caso o modelo acerta e em qual erra** (desempenho por grupo).
- [x] Notebook novo (`trabalho_itens_6_7.ipynb`) — o item 6 não importa `bus_bra_funcoes.py` (não precisa de TensorFlow)
- [x] Recuperar o `ID` de cada previsão: os `.pkl` guardam só `(y_verdadeiro, probabilidade)` por fold, **sem ID**.
      As previsões saem na ordem das linhas da tabela (`eh_teste = kfold == fold_num` em `treinar_e_salvar()`),
      então filtrar `bus_data.csv` + `kFold` pelo mesmo fold, na mesma ordem
- [x] Conferir a correspondência: o `y` guardado no `.pkl` tem que ser igual ao rótulo das linhas filtradas, em todos os 5 folds
- [x] Juntar previsões + tabela do BUS-BRA numa tabela só (uma linha por imagem)
- [x] Desempenho por BI-RADS (destaque para BI-RADS 4)
- [x] Desempenho por histologia (tipo de patologia)
- [x] Desempenho por tamanho da lesão (área da máscara ou BBOX)
- [x] Desempenho por aparelho (`Device`) — liga com o achado do Grad-CAM
- [x] Conferido: a acurácia agregada do 3a é **73,6%** (1.380/1.875), igual à média dos folds (0,7356 ± 0,0267). O "74,08%" do item 8 é de uma execução antiga

### Item 7 — Teste externo no Breast-Lesions-USG (FEITO em 23–24/10 — `treino_Breast_7.py`; resumo em `resultados/comparacao_item7.md`)
> Os itens abaixo foram todos feitos no `treino_Breast_7.py` (ROI, previsões 3f/3g, métricas, matriz, ROC,
> análise por BI-RADS e baseline só BI-RADS). Ficaram sem marcar porque a lista é anterior; só o opcional (3a/3b) não foi feito.
- [x] Começado: `treino_Breast_7.py` lê a planilha (passar para o notebook dos itens 6/7)
- [x] `value_counts()` do BI-RADS: 1 (4), 2 (30), 3 (37), 4a (44), 4b (46), 4c (49), 5 (46)
- [ ] **Atenção — tipo da coluna:** é `object` com **tipos misturados** (1/2/3/5 são `int`, 4a/4b/4c são `str`). Por isso `!= "1"` não remove os normais e `.sort_index()` quebra (`int` vs `str`). Normalizar com `breast["BIRADS"].astype(str).str.strip()` antes de filtrar/ordenar
- [ ] Criar coluna nova `BIRADS_num` (1º caractere → número); conferir 2=30, 3=37, 4=139, 5=46 depois de tirar os 4 BI-RADS 1
- [ ] `pd.crosstab` BI-RADS × classificação (malignos devem aumentar de 4a → 4c)
- [ ] Anotar para o artigo: BI-RADS 4 = 55% do Breast-Lesions-USG (teste externo com mais casos difíceis); juntar 4a/4b/4c perde informação (limitação)
- [ ] Referência de comparação: Bianconi et al. (2025) — 252 lesões, features handcrafted + CNN como extratora + ensemble, 3-fold.
      **Conferir no artigo** qual acurácia é do Breast-Lesions-USG (anotações dizem 80,2% e 87,5%). Não é comparação direta: eles treinaram no próprio banco
- [ ] Adaptar `gerar_roi_bbox()` aos nomes `Image_filename` / `Mask_tumor_filename`
- [ ] Remover os 4 casos `normal` (252 lesões) — usar `breast[breast["BIRADS"].astype(str).str.strip() != "1"]` (o `!= "1"` direto **não** funciona: os `1` são `int`)
- [ ] Prever com os 5 modelos de fold do 3f e do 3g, média das probabilidades
- [ ] (Opcional) 3a e 3b também, para comparar
- [ ] Métricas + matriz de confusão + ROC; comparar com a validação cruzada

### Item 8 — Artigo científico
- [ ] Definir modelo/formato do artigo com a professora (template, limite de páginas)
- [ ] Introdução + trabalhos relacionados (item 2, `documentation/Artigo_referencias_ok.docx`)
- [ ] Métodos (itens 1 e 3 — base: `relatorio_treinos_parte3.md`)
- [ ] Resultados (itens 3, 6, 7) + Discussão (itens 4, 5) + Limitações + Conclusão
- [ ] Escolher **uma** convenção de métricas (média ± desvio dos folds, como pede o enunciado) — hoje há duas, mas elas praticamente coincidem (3a: 0,736 agregada × 0,7356 média)
- [ ] Limitação: 3f/3g usam a máscara do especialista (na clínica ninguém desenha a lesão antes); BI-RADS como entrada = sistema de segunda opinião
- [ ] **Melhoria sugerida (trabalhos futuros, NÃO retreinar antes da entrega):** early stopping no 3f/3g.
      Decidido em 11/11: só aumentar as épocas (ex.: 50) **não** deve melhorar, porque o modelo guardado é o da última
      época, e a loss de validação do 3f tem o mínimo por volta da época 6–8 (≈ 0,34 na média; fold 3: 0,448 na época 5 → 0,551 na 20).
      O Gómez-Flores usa 100 épocas, mas guarda a época de **menor loss de validação**: a diferença é a seleção, não o número de épocas.
      Sugestão para o artigo: `EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True)` com `epochs=50` como teto
      (é legítimo: a validação é um fold separado do teste). Ganho esperado: mais estabilidade entre folds (menor DP, fold 3)
      e talvez melhor generalização no Breast. A AUC do BUS-BRA (0,929) já está no nível do artigo. Hipótese, não testada
- [ ] **Revisar com perguntas guiadas o código dos modelos 3c–3g** (`gerar_roi_bbox`, `criar_modelo_multimodal_3canais`, `treinar_e_salvar`) para conseguir explicar na arguição
- [ ] (Opcional) IC 95% da AUC por bootstrap; métricas agregadas por paciente
- [ ] Revisar números do texto contra os `.pkl` antes de entregar
- [ ] Preparar apresentação (entrega adiada para 19/11)

## B) Organização do projeto (depois do trabalho entregue ou quando sobrar tempo)

**Regra: não apagar nada antes de conferir. Primeiro mover para `_arquivo/`, apagar só depois da entrega.**

Estrutura final proposta:
- `data/` — dados brutos
- `notebooks/` — `trabalho_bus-bra.ipynb` (item 1), `trabalho_parte_3.ipynb` (item 3), `trabalho_itens_6_7.ipynb`
- `src/` ou raiz — `bus_bra_funcoes.py`, `treino_3f_3g.py`, `grad_cam.py`
- `resultados/` — `.pkl`, `.keras`, `graficos/`
- `artigo/` — texto final, referências, figuras
- `_arquivo/` — tudo que é versão antiga

Candidatos a mover para `_arquivo/` (conferir um a um):
- [ ] `trabalho_1.pynb` — **cópia idêntica** de `trabalho_1.ipynb` (extensão errada) → pode apagar
- [ ] `trabalho_1.ipynb`, `arquivo_tarefa1.ipynb`, `pipeline_enxuto_tarefa1[CD].ipynb`, `pipeline_unico_tarefa1.ipynb` — versões antigas da Tarefa 1 (a refeita é `trabalho_bus-bra.ipynb`)
- [ ] `scripts/` — pipeline antigo da 1ª versão (CLAHE, 10 flags de qualidade); os modelos finais não usam
- [ ] `data/preprocessed/` — saída do pipeline antigo (só `pipeline_unico_tarefa1.ipynb` usa); `data/processed/` está vazia
- [ ] `reports/` — relatórios do pipeline antigo
- [ ] `tabela_explica_itens_1a_1f.md`, `explicacao_item_1f_preprocessamento.md`, `roteiro_apresentacao_pipeline.md`, `passo_a_passo_colab.md` — descrevem o pipeline antigo
- [ ] `resumo_item3.txt` — substituído por `relatorio_treinos_parte3.md`?
- [ ] `results_plots/` — pasta vazia → pode apagar
- [ ] `data/Breast-Lesion.zip` — já está descompactado
- [ ] Material de estudo/prova (não é do trabalho) → pasta `estudos/`: `teste_pratico_visao_computacional.ipynb`, `simulados/`, `scripts/prova_pratica.ipynb`, `scripts/simulado_mlp_csv.ipynb`, `scripts/mateira_exemplo_rapido.ipynb`, `scripts/pneumonia_tabular_simulada.csv`, `scripts/gerar_simulado_docx.py`
- [ ] `documentation/` — várias versões do mesmo .docx (`documentation_reviewed_reviewed.docx`, `~$rtifo_referncias.docx` é arquivo temporário do Word)
- [ ] `.gitignore`: incluir `.DS_Store`, `.ipynb_checkpoints/`, `__pycache__/`, `resultados/*.keras`, `resultados/*.npy`
- [ ] Atualizar `README.md` com a estrutura nova
- [ ] Commit da organização

---

# Histórico (1ª versão — desatualizado)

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