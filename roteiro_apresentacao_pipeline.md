---
title: "Roteiro de apresentacao: Pipeline completo em Python para BUS-BRA + Breast-LesionsUSG"
disciplina: Aprendizado Profundo e Visao Computacional
autor: Denise Munchen
data: 2026-08-10
duracao_prevista: 15 minutos + 5 min perguntas
publico_alvo: Professora + turma
---

# Roteiro de apresentacao: Pipeline completo em Python para BUS-BRA + Breast-LesionsUSG

> Documento de apoio para apresentacao da Tarefa 1 e da Tarefa 2.
> Estruturado em **5 blocos de 2-3 minutos cada** + 1 bloco bonus de 1 min + FAQ ao final.
> Cada bloco contem: Roteiro de FALA (para ler), O QUE ABRIR NA TELA e PERGUNTA_PROVAVEL + resposta pronta.

---

## Sumário

| Bloco | Titulo | Duração | O que vai ser dito? |
|-------|--------|---------|-----------------|
| 1 | O problema que eu queria resolver | 2 min | Contextualizacao objetivo, 6 itens 1a-1f x 3 niveis, 11 scripts + 4 modulos utils |
| 2 | Como unifiquei dois datasets de formatos totalmente diferentes | 3 min | BUS-BRA vs Breast-LesionsUSG (2 formatos nativos!), schema comum 32 campos, 3 CSVs por banco + 3 unificados (PASSO 6 Breast), concat_common_cols |
| 3 | EDA bivariado com significancia estatistica — nao e so plotar | 3 min | Qui-quadrado + Mann-Whitney, balanceamento 1422B/705M (2127), gradiente BI-RADS 1.7% → 6.2% → 59.6% → 95.1% MONOTONICO (sanity check) |
| 4 | Qualidade de imagem: 10 flags AUTOMATIZADAS + wrapper anti-quebra para Colab | 3 min | Metricas OpenCV/Sobel/IQR, 10 flags, BUS-BRA 41 low-contrast (esperado!), Breast 0 flags, `quality_row_safe` try/except GIGANTE anti-crash lote |
| 5 | Pre-processamento de imagem — pipeline de 4 passos + avaliacao antes/depois | 3 min | Crop quadrado c/ 15% margem → CLAHE → Resize/Pad 256x256 → Norm 0-255; ΔIQR +24, Δmask_frac 5% → 27% (QUADRUPLICOU!) |
| Bonus | Tudo comentado em PT + repositorio organizado | 1 min | Docstrings + # PASSO N em todos os 15 .py; passo a passo colab; .gitignore 5 blocos versiona .py e .md |
| Item 2 | Levantamento Literatura 2024-2026 (se houver tempo) | 3 min | 9 referencias, 5 trabalhos correlatos, 5 lacunas L1-L5, 6 baselines Item 3 |
| — | Perguntas e respostas | 5 min | FAQ (7 + 4 adicionais) |
| **Total** | | **~19 min** | |

---

## 📖 Bloco 1 — O problema que eu queria resolver (2 minutos)

### Roteiro de FALA (ler na apresentacao):

> "Boa tarde, professora e colegas. O objetivo dessa etapa foi transformar **dois datasets de ultrassom de mama crus** — o BUS-BRA, brasileiro do INCA, e o Breast-LesionsUSG, polonês do TCIA — em **uma base pronta para deep learning**, com controle de qualidade e analise estatistica bivariada formal.
>
> A tarefa era 6 itens (1a a 1f) aplicados em **3 niveis**: BUS-BRA isolado, Breast-LesionsUSG isolado e conjunto unificado. Para eu nao repetir codigo eu dividi em **11 scripts executaveis** + **4 modulos utilitarios compartilhados** em `scripts/`:
> `common_utils.py` pra limpeza de dados e gerar o target binario;
> `eda_utils.py` pra testes estatisticos e graficos;
> `quality_utils.py` pra calculo de metricas de qualidade de imagem e flags;
> `preprocess_utils.py` com todo o pipeline de imagem em 4 passos.
>
> Como a gente roda tudo no Google Colab com Drive, eu documentei em `passo_a_passo_colab.md` a estrutura de pastas exata e a ordem correta de rodar os 11 scripts. E versiono tudo no GitHub com um `.gitignore` estruturado — so entram .py e .md, nada de dados brutos ou PNGs (que ocupariam 2GB no repo)."

### O QUE ABRIR NA TELA

1.  `README.md` — mostrar o **checklist formal da Tarefa 1** L41-L48 (1a a 1f x 3 niveis, tudo ✅).
2.  `TODO.md` — mostrar as 3 seções BUS-BRA, Breast, Conjunto **todas marcadas [x]**.
3.  `passo_a_passo_colab.md` — dar uma olhada rapida no Sumario.

### Pergunta PROVAVEL que a professora vai fazer:

> **Pergunta:** Por que scripts separados e nao um unico .ipynb como faziamos em aula?
>
> **Resposta pronta (30 segundos):**
> Por 3 motivos:
> **1. Reprodutibilidade linear** — `main()` executa do inicio, sem risco de rodar celula fora de ordem e ficar com estado oculto no kernel do Colab.
> **2. Reuso** — a mesma funcao `preprocess_pair` uso no BUS e no Breast sem copiar e colar 500 linhas; se eu ajeito um bug num lugar, os dois bancos ganham.
> **3. Versionamento no Git** — diff de .py mostra a linha que mudou; diff de .ipynb mostra JSON gigante com PNG em base64 inutil.
>
> Mas eu mantenho um estilo aula tambem: o passo a passo Colab mostra como montar um notebook orquestrador chamando os 11 scripts via `!python $PROJ/scripts/xxx.py` — e o melhor dos dois mundos."

---

## 📖 Bloco 2 — Como unifiquei dois datasets de formatos TOTALMENTE diferentes (3 minutos)

### Roteiro de FALA:

> "Agora a etapa de organizacao 1a e 1b. A maior dificuldade aqui foi que **os dois bancos vieram em formatos NATIVOS COMPLETAMENTE DIFERENTES** — eles nao conversavam de jeito nenhum:
>
> **BUS-BRA** veio com 3 CSVs: `bus_data.csv`, `5-fold.csv`, `10-fold.csv`. E duas pastas **separadas**: `Images/` para imagens e `Masks/` para as mascaras — tudo organizadinho.
>
> Ja o **Breast-LesionsUSG** veio com 1 XLSX clinico (`BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx`) e **UMA UNICA pasta `Images/`**, onde as imagens e as mascaras ficam **MISTURADAS**; a mascara tem sufixo `_tumor.png`. Nao existe pasta `Masks/` — eu tive que confirmar isso no proprio site oficial da base semana passada.
>
> Entao eu escrevi **dois scripts organizadores**:
> - `organizar_bus_bras.py` com 4 passos pra ler o formato BR;
> - `organizar_breast_lesions.py` com 5 passos pro formato polones.
>
> Ambos geram **3 arquivos padronizados por banco** num schema comum de 32 campos: dataset, case_id, image_file, mask_file, birads, classification, target_malignant 0/1, has_tumor, caminhos absolutos e flags de existencia em disco.
>
> E no **PASSO 6 do organizador do Breast** (o ultimo a rodar) eu junto os dois bancos usando **apenas as colunas comuns** (intersecao) e gero os 3 CSVs unificados `trabalho_dados_organized.csv`, `_tumor_only.csv` e `_valid_images.csv` com **2127 lesoes no total** (1875 BUS + 252 Breast).
>
> No Breast eu tambem removi 4 casos normais sem lesao (remocao item 1b). Para nao dar erro no Colab se por acaso o CSV unificado ainda nao exista, o EDA conjunto tem um **fallback** que recria a base on-the-fly — robustez."

### O QUE ABRIR NA TELA (1 tela por minuto):

1.  `organizar_bus_bras.py` — docstring do TOPO (L1-L16) com objetivo + PASSO 1..4.
2.  `organizar_breast_lesions.py` — **PASSO 6** (L346-L351), onde os CSVs unificados sao gerados.
3.  Funcao `concat_csv_preserve_common_cols` (L130-L161) — explicar a decisao de intersecao.

### Pergunta PROVAVEL:

> **Pergunta:** Por que colunas comuns e nao uniao com NaN?
>
> **Resposta:** Na analise combinada eu so quero comparar o que eu MEDI nos DOIS bancos. `width/height` so existem no BUS-BRA (vem do bus_data.csv), `age_years` so no Breast. Se eu unisse, encheria de NaN e daria KeyError no boxplot — ali como de fato deu no primeiro teste no Colab, e eu ajustei pra intersecao depois.

---

## 📖 Bloco 3 — EDA bivariado com significancia estatistica — NAO e so plotar! (3 minutos)

### Roteiro de FALA:

> "Agora a analise exploratoria 1c. Aqui eu nao queria so grafico bonito — queria **testes de hipotese formalizados**:
>
> **Variaveis categoricas** (dataset vs target, BI-RADS vs target) usei **Qui-quadrado** (`chi2_contingency` do SciPy) com valor-p.
> **Variaveis continuas** (idade, largura, altura, fracao de lesao vs target) usei **Mann-Whitney U bilateral** e AUC de Mann-Whitney, **NAO teste t** — porque distribuicoes de tamanho de lesao em US sao sempre assimetricas e cheias de outliers, violam a normalidade.
>
> Tudo isso esta em funcoes reutilizaveis no modulo `eda_utils.py`. Os 3 scripts de EDA (por banco e conjunto) so chamam essas funcoes com parametros diferentes.
>
> **O resultado mais importante que eu validei foi o gradiente BI-RADS monotônico PERFEITO — meu sanity check**:
> - BI-RADS 2 (benigno) → taxa 1,7% de malignidade;
> - BR3 → 6,2%;
> - BR4 → 59,6%;
> - BR5 → 95,1%.
>
> Subiu estritamente — e cai exatamente nas faixas esperadas da ACR. O Qui-quadrado deu χ² ≈ 1007, p-valor ≈ 4.58×10⁻²¹⁸ — fortissima associacao.
>
> Isso me provou 3 coisas ao mesmo tempo:
> (1) o target `target_malignant` estava codificado certo;
> (2) a harmonizacao das subcategorias 4a/4b/4c → 4 estava correta;
> (3) os joins internos do organizador nao perderam dados.
>
> O balanceamento final (item 1d) ficou: 1422 benignos (66,9%) vs 705 malignos (33,1%) na base unificada — desbalanceamento leve, administravel com pesos de classe ou focal loss no treino."

### O QUE ABRIR NA TELA:

1.  `eda_utils.py` — topo do modulo com os 5 servicos do utilitario + funcao `chi_square_assoc` e `continuous_target_assoc`.
2.  No terminal / Colab rodar: `!grep -A 8 "malignant" reports/eda/combined/combined_eda_report.txt | head -60` — mostra a tabela de balanceamento + tabela BI-RADS.
3.  (Melhor ainda!) Abrir **figura**: `reports/eda/combined/rate_by_birads.png` — visual do gradiente.

### Pergunta PROVAVEL:

> **Pergunta:** Por que Mann-Whitney e nao t-teste?
>
> **Resposta:** Porque Mann-Whitney e **nao-parametrico** — compara ranks, nao precisa de normalidade nem homocedasticidade. Em amostras pequenas ou distribuicoes assimetricas (como area de tumor) e o teste recomendado em artigos clinicos. A limpeza e a codificacao do target ficaram centralizadas em `common_utils.py` — se mudar a codificacao `benign=0/malignant=1`, eu so altero 1 funcao e tudo reflete."

---

## 📖 Bloco 4 — Qualidade de imagem: 10 flags AUTOMATIZADAS + wrapper anti-quebra Colab (3 minutos)

### Roteiro de FALA:

> "Etapa 1e de qualidade. Aqui o objetivo era evitar garbage-in-garbage-out antes de treinar qualquer CNN. Eu implementei em `quality_utils.py` um modulo que calcula **metricas numericas POR IMAGEM** com PIL e OpenCV: largura, altura, aspect, media, desvio, IQR, P05/P90 para faixa dinamica, desvio da borda 4% vs centro (pra detectar moldura preta de aparelho), densidade de bordas com **Sobel** no percentil 90, e fracao de tumor na imagem a partir da mascara.
>
> A partir de 10 thresholds, gerei **10 flags binarias**:
> 1.  missing imagem; 2. missing mascara; 3. corrupt imagem; 4. corrupt mascara; 5. mascara vazia; 6. tumor muito pequeno (<0.1% do frame); 7. tumor enorme (>90% — provavel anotacao errada); 8. moldura constante na borda; 9. baixo contraste (IQR baixo); 10. centro baixa variancia.
>
> A maior dor de cabeca aqui foi o **Google Colab**. De 2127 imagens, 1 ou 2 dao timeout de IO no Drive no meio do `Image.open()` — antes o pipeline quebrava inteiro com KeyError ou UnidentifiedImageError. Resolvi com um **wrapper `quality_row_safe`** que envolve TODA a `quality_row()` num try/except gigante: se der erro ele loga qual image_id deu problema, marca `flag_corrupt_image=True` numa linha com o schema todo preenchido, e **segue em frente**. Nao trave mais.
>
> Tambem adicionei **contadores de progresso a cada 100 imagens no BUS e a cada 50 no Breast** — no Colab nao tem barra, o usuario acha que travou sem esse log.
>
> **Resultados:** BUS-BRA teve 41 imagens de baixo contraste (2.2%, esperado!) e 0 missing / 0 corrupt / 0 mascara vazia. Breast-LesionsUSG teve **0 flags acesas** — as 252 imagens sao todas de alta qualidade, esperado de um banco curado TCIA."

### O QUE ABRIR NA TELA:

1.  `quality_utils.py` — mostrar as funcoes `quality_row` e o wrapper `quality_row_safe` (L323-L414).
2.  `quality_bus_bra.py` — loop com progresso a cada 100 imagens.
3.  Figuras: `reports/quality/bus_bra/flags_summary.png` (os 41 low-contrast) + `reports/quality/combined/hist_tumor_mask_fraction_by_dataset.png`.

### Pergunta PROVAVEL:

> **Pergunta:** Por que Sobel e nao so histograma pra qualidade?
>
> **Resposta:** Porque tem imagem com histograma OK mas sem estrutura nenhuma — borrão total. O Sobel mede densidade real de bordas visiveis. Ja o desvio de borda < threshold pega aquelas molduras pretas 4% em volta que, se nao forem cortadas, o crop quadrado incluir e a CNN aprende a moldura como padrao — leakage serio."

---

## 📖 Bloco 5 — Pre-processamento: pipeline 4 passos + avaliacao ANTES/DEPOIS (3 minutos)

### Roteiro de FALA:

> "Ultima etapa do Item 1, a mais importante: o pre-processamento 1f. Essa etapa e o que realmente afeta a acuracia da CNN depois. Implementei um pipeline **reproduzivel e parametrizavel** em 4 passos bem definidos no modulo `preprocess_utils.py`:
>
> **PASSO 1: Crop quadrado centrado na lesao com 15% de margem** — eu nao faço resize direto da imagem toda porque a lesao ocupava so 5-6% do frame e a CNN nao ia aprender nada do sinal.
>
> **PASSO 2: CLAHE (Contrast Limited Adaptive Histogram Equalization)** com clip=2 e tile 8×8. Melhora contraste LOCAL sem estourar brilho global. Esse passo foi endossado por um paper de 2024 do Wei et al., que mostrou +6 pontos percentuais de ACC no ViT so com o CLAHE.
>
> **PASSO 3: Resize + padding quadrado para 256×256.** Aqui tem um detalhe CRITICO: na imagem eu uso interpolação `INTER_AREA` (boa pra reduzir). Na **mascara** eu uso **INTER_NEAREST** — se usar interpolacao linear na mascara, ela ganha valores 128 no contorno e deixa de ser binaria — eu perdi 1 dia debugando esse bug no passado, entao ficou EXPLICITO no codigo o porquê dessa diferenca. 256 e potencia de 2 — perfeito pra U-Net sem off-by-one, e deixa folga pra aplicar RandomCrop(224) de augmentation no treino.
>
> **PASSO 4: Normalizacao 0–255 uint8 POR IMAGEM individual,** nao globalmente. Cada exame de US vem com um ajuste de brilho diferente do tecnico.
>
> Depois, o `preprocess_combined_eval.py` junta os dois CSVs e calcula os deltas antes x depois. **O resultado mais esperado que tivemos:** a fracao mediana de lesao na imagem **passou de 6.2% para 26% no BUS** e de 4.9% para 27.8% no Breast — **QUADRUPLICOU** (aumento medio de 18 pontos percentuais). O IQR (contraste) subiu ~24-30 pontos, exatamente o que o CLAHE prometia. Tudo compativel com o desenho do pipeline."

### O QUE ABRIR NA TELA:

1.  `preprocess_utils.py` — a funcao `preprocess_pair` inteira (tem `# Passo 1..4` marcados no codigo).
2.  Mostrar a observacao do INTER_NEAREST na mascara binaria (linha apropriada).
3.  Figuras: `reports/preprocessing/combined/hist_combined_orig_mask_fraction.png` (antes/depois da fracao) + `reports/preprocessing/bus_bra/hist_compare_orig_iqr.png` (antes/depois contraste IQR).

### Pergunta PROVAVEL:

> **Pergunta:** Por que 256×256 e nao 224 da ImageNet?
>
> **Resposta:** 224×224 e o tamanho da entrada de ResNet/DenseNet. Eu escolhi 256 **um pouco maior** porque, no treino, eu posso aplicar `RandomCrop(224,224)` como data augmentation sem perder informacao de borda. 256 tambem e potencia de 2 — deixa encadeamento do U-Net muito mais limpo, sem aquele off-by-one chato no encode/decode. E se quiser mudar depois, e tudo centralizado numa constante `TARGET_SIZE` — troquei um lugar, os dois bancos saem no novo tamanho.

---

## 📖 Bloco BONUS (1 minuto) — Tudo comentado em PT + .gitignore + passo a passo Colab

> "Para eu mesma nao me perder daqui a 6 meses — **cada um dos 15 arquivos .py tem**:
> - Uma docstring NO TOPO explicando objetivo e passo a passo numerado;
> - Marcadores `# PASSO N:` antes de cada bloco logico da main;
> - Docstrings em portugues em TODAS as funcoes publicas dos utilitarios.
>
> Tudo isso versionado no GitHub com .gitignore estruturado em 5 blocos (dados brutos, artefatos, cache Python, sistema e IDE, temporarios). Primeiro commit ficou com 22 arquivos e <1MB — nenhum PNG ou CSV pesado entrou.
>
> E pra rodar no Colab, `passo_a_passo_colab.md` explica a estrutura de pastas do Drive, a ordem correta e as celulas de verificacao — tudo 100% confirmado funcionar na semana passada."

---

## 📖 Se sobrar TEMPO EXTRA — Item 2 (Levantamento Literatura 2024-2026) — ~3 min

> "Para a Tarefa 2, eu fiz um levantamento focado na janela 2024-2026 (pos revisao Virmani 2022, que cobriu 60+ trabalhos ate 2021). Eu centralizei 9 referencias em `scripts/referencias_bibliograficas.py` (um arquivo Python so pra referencias, conforme minha convencao) e um texto de 7 secoes em `simulados/item2_levantamento_literatura.md`.
>
> Os **5 trabalhos correlatos** que eu destaquei:
> 1.  Bianconi 2025 — comparou 19 familias de features no **MESMO Breast-LesionsUSG n=252**, ensemble product rule 87.5% ACC — esse eh nosso baseline direto.
> 2.  Wen 2025 — DenseNet121 > ResNet > EffB0 > ViT para binario SEM ROI, AUC 0.93 — *justifica DenseNet121 como primeiro baseline Item 3*.
> 3.  Koshy 2026 — HED-Net ensemble EffB7+Dense121+ConvNeXT+XGB.
> 4.  Wei 2024 — CLAHE + ViT ACC 94.57% BI-RADS multinomial *endossa o CLAHE do item 1f*.
> 5.  Ye 2025 — Multimodal LightGBM (DL+Radiomica+Clinicos) AUC 0.861 externo em BI-RADS 4A.
>
> A partir disso eu identifiquei **5 lacunas** que nosso trabalho preenche (L1 = primeiro estudo conjunto BUS+Breast 2127; L2 = 10 flags sistematizados; L3 = pipeline com Δ quantificados; L4 = arqs modernas nos folds BUS-BRA oficiais; L5 = baseline aberto multimodal) e **6 niveis de baselines para o Item 3**: SVM/RF → DenseNet121 → EffB0 → ViT → Ensemble → Multimodal LightGBM."

---

## 🎤 FAQ FINAL — Perguntas e respostas prontas

| # | Pergunta Provavel | Resposta Curta | Local no Codigo |
|---|---|---|---|
| 1 | Scripts sao idempotentes? Roda duas vezes da na mesma coisa? | Sim — todos writes usam modo sobrescrita. | Todos write_csv, to_csv, fig.savefig dos utils. |
| 2 | Como tratou casos normais sem tumor no Breast? | Removi 4 no filtro has_tumor PASSO 2 organizador. | organizar_breast_lesions.py L280-L287 |
| 3 | Testes para qualidade das mascaras? | 3 flags: empty (≤4px), tiny (<0.1%), huge (>90%). | quality_utils.py L285-L293 |
| 4 | Roda no Mac, Linux E Colab? | Sim — paths baseados em `Path(__file__).parents[1]`. | Topo de TODO script. |
| 5 | Missing idade/BI-RADS no CSV combinado? | `pd.to_numeric(coerce)` + `if feature in df.columns` antes de Mann-Whitney. | eda_utils.py continuous_target_assoc |
| 6 | Por que 4 passos preproc e nao so resize? | Crop + CLAHE removem variabilidade aparelho e aumentam em 4x a lesao. Literatura mostra que isso impacta mais que tamanho da CNN. | preprocess_utils.py pipeline |
| 7 | Arquivo combinado nao tem width/age? | Correto: intersecao de colunas. Analise individual usa CSV do banco especifico. | concat_csv_preserve_common_cols (L130) |
| 8 (nova!) | Onde esta a tabela completa dos 9 trabalhos correlatos? | No texto do Item 2 secao 4 — 7 linhas com Ref, Datasets, Pre-proc, Arq, Tarefa, ACC, AUC. | simulados/item2_levantamento_literatura.md Seção 4 |
| 9 (nova!) | Quais baselines o Item 3 vai rodar PRIMEIRO? | Primeiro DenseNet121 TL ImageNet (melhor CNN Wen 2025). Depois EffB0 comparar custo-beneficio. Depois SVM handcrafted como linha de base baixa. | TODO.md Item 3.1 ordem. |
| 10 (nova!) | Como vai fazer o split do BUS-BRA? | Usar os **folds 5/10 OFICIAIS** do paper Gomez-Flores 2024 — nao inventar split aleatorio (para comparar diretamente com baselines oficiais ResNet18/50 do paper). | TODO.md Item 3.2 Protocolo. |

---

## 🔑 Dicas finais para a apresentacao:

1.  **Nao abra arquivo por arquivo e va lendo codigo.** Mostre o mapa primeiro (README/TODO), depois 1 tela por modulo, depois os RESULTADOS. O interesse da banca e **o POR QUE de cada decisao**, nao a sintaxe Python.
2.  **Se faltar 3 minutos:** Aborte o Bloco 4 (qualidade) e encerre mostrando o **gradiente BI-RADS monotônico** + **Δmask_frac do preproc (x4)** — sao os dois pontos mais fortes.
3.  **Tenha aberto no Colab** o checklist final com todos os artefatos marcados OK. Se alguem perguntar "tem como provar que tudo rodou?" — mostra a tela verde [OK].
4.  **No git** — antes de apresentar, rode no terminal `git log --oneline -10` para ter na ponta da lingua os 3 ultimos commits.
5.  **Respire fundo:** voce executou TODO o checklist 1a-1f ✅ nos 3 niveis, tem documentacao e um item 2 estruturado — a parte mais dificil do trabalho voce ja fez.

Boa sorte! Vai arrasar. 🚀