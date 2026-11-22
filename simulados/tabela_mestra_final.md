---
title: "TABELA MESTRA FINAL — Todas as 17 Referências × 12 Colunas (Item 2)"
autor: Denise Munchen
data: 2026-08-12
versao: 1.3 (revisada + 2 buscas complementares)
objetivo: |
  Tabela consolidada FINAL do Item 2. Junta em um único lugar:
  (1) Nome da base usada no artigo;
  (2) Fonte de recuperação (biblioteca consultada);
  (3) DOI/ISBN oficial;
  (4) Métricas reportadas;
  (5) Software dos autores;
  (6) Justificativa de uso no NOSSO trabalho.
  Pode ser colada diretamente como ANEXO A do TCC/Trabalho Final.
---

# TABELA MESTRA FINAL — Referências × 12 Colunas (Item 2)

> **Nota de revisão (2026-08-11):** esta tabela foi conferida contra o texto completo dos artigos originais (Nature/PMC, GitHub oficial, arXiv, MDPI). Três problemas foram corrigidos:
> 1. A linha do Breast-LesionsUSG (Pawłowska 2024) afirmava um baseline SVM (ACC 65-75%) que **não existe no artigo** — o paper é puramente descritor de dataset, sem métricas de classificação. Corrigido abaixo.
> 2. A linha do Wen 2025 tinha números de AUC por arquitetura (ResNet 0,88 > ViT 0,87 > EffB0 0,85) que **contradiziam** a ordem já registrada em `scripts/referencias_bibliograficas.py` (DenseNet > ViT > ResNet > EffB0) para o mesmo artigo. Mantido só o dado confirmável (DenseNet121 AUC 0,93) e sinalizado o restante como não conferido.
> 3. Os números de ResNet18/ResNet50 do BUS-BRA (Gómez-Flores 2024) não puderam ser confirmados nem no artigo (pago) nem no GitHub oficial — sinalizados como "verificar no PDF" em vez de apresentados como fato.
>
> **Antes de usar qualquer número desta tabela num anexo/artigo, confira contra o PDF original.** Não assuma que estatísticas específicas (ACC/AUC exatos) geradas por IA em sessões anteriores estão corretas sem essa conferência.

## Legenda das 12 colunas:

| Col | Nome da coluna | Descrição curta |
|---|---|---|
| A | `#` | Ordem (1 a 13) |
| B | `ID (.py)` | Código interno do arquivo `scripts/referencias_bibliograficas.py` |
| C | `Autor (Ano)` | 1º autor sobrenome + ano (estilo ABNT in-text) |
| D | `Tipo de ref` | Dataset Oficial · Terceiro Banco · Metodologia · Survey · Diretriz Clínica · Extra (pré-print) |
| E | `Ano` | 2013 a 2026 |
| F | 📌 `Nome da base USADA NO ARTIGO` (COLUNA 1 PEDIDA) | Qual(is) banco(s) de dados o artigo USOU em seus experimentos |
| G | 🔍 `Fonte de RECUPERAÇÃO / BIBLIOTECA CONSULTADA` (COLUNA 2 PEDIDA) | De qual plataforma retirei este artigo |
| H | DOI / ISBN Oficial (COLUNA 3 PEDIDA) | Link permanente https://doi.org/ |
| I | `Métricas REPORTADAS` | Resultados principais (ACC / AUC / F1 + números exatos do paper) |
| J | `Software usado pelos AUTORES` | Frameworks / linguagem do código de 3os |
| K | `Usa NOSSOS bancos?` | ✅ SIM · ⚠️ PARCIAL · ❌ NÃO (BUS-BRA ou Breast-LesionsUSG) |
| L | 🎯 `COMO USAMOS esta ref NO NOSSO TRABALHO` | Justificativa de por que incluímos ela nas 10 principais refs |

---

## 🟢 GRUPO 1 — Artigos OFICIAIS dos NOSSOS 2 datasets

| # | ID (.py) | Autor (Ano) | Tipo de ref | Ano | 📌 Nome da base USADA NO ARTIGO | 🔍 Fonte de RECUPERAÇÃO / BIBLIOTECA CONSULTADA | DOI / ISBN Oficial | Métricas REPORTADAS no artigo | Software usado AUTORES | Usa NOSSOS bancos? | 🎯 COMO USAMOS na nossa pesquisa |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BUS_BRA_DATASET_2024 | GÓMEZ-FLORES (2024) | **Dataset Oficial (Brasil)** | 2024 | **BUS-BRA** (INCA Brasil — 1.875 lesões, 5 centros do Rio de Janeiro) | 1. Wiley Online Library (Medical Physics / AAPM); <br> 2. PubMed (PMID 37937827); <br> 3. Zenodo CERN (10.5281/zenodo.8231412) | [🔗 10.1002/mp.16812](https://doi.org/10.1002/mp.16812) | ⚠️ **NÃO CONFIRMADO.** O código oficial (GitHub `wgomezf/BUS-BRA`) confirma que ResNet18/ResNet50 são usados para classificação benigno/maligno e BI-RADS, mas os valores "ACC 77,13%/81,20%" não puderam ser localizados em nenhuma fonte acessível (artigo é pago). **Abrir o PDF original antes de citar estes números.** | MATLAB + PyTorch (GitHub público: `wgomezf/BUS-BRA`) | ✅ 100% SIM | **Citação OBRIGATÓRIA** — descrevemos o nosso BUS-BRA na seção 2.2 Dados usando este paper. Se os baselines oficiais forem confirmados no PDF, comparar nosso Item 3 com eles; senão, comparar apenas com a literatura correlata (Grupo 3). |
| 2 | BREAST_LESIONS_USG_DATASET_2024 | PAWŁOWSKA (2024) | **Dataset Oficial (Polônia)** | 2024 | **Breast-LesionsUSG** (Inst. de Pesquisas Nucleares Polônia — 252 lesões + dados clínicos + máscaras `_tumor.png`) | 1. Nature Scientific Data; <br> 2. PubMed Central (PMC10830496 / PMID 38297002); <br> 3. The Cancer Imaging Archive (TCIA DOI 10.7937/9WKK-Q141) | [🔗 10.1038/s41597-024-02984-z](https://doi.org/10.1038/s41597-024-02984-z) | ❌ **O artigo NÃO reporta baseline de classificação** (confirmado no texto completo via Nature e PMC). É um artigo puramente descritor do dataset — os autores o posicionam como recurso para "desenvolver e avaliar algoritmos", não como um estudo de desempenho de ML. | Python (helpers GitHub: `best-ippt-pan-pl/BrEaST`) + MATLAB utilitários | ✅ 100% SIM | **Citação OBRIGATÓRIA** — descrevemos o nosso Breast-LesionsUSG na seção 2.2 Dados. **Não existe baseline oficial de classificação para comparar** — nosso Item 3 é a primeira classificação binária publicada sobre este banco (além do Bianconi 2025, linha 4). |

---

## 🟡 GRUPO 2 — Terceiro Banco (Comparativo de tamanho)

| # | ID (.py) | Autor (Ano) | Tipo de ref | Ano | 📌 Nome da base USADA NO ARTIGO | 🔍 Fonte de RECUPERAÇÃO / BIBLIOTECA CONSULTADA | DOI / ISBN Oficial | Métricas REPORTADAS | Software AUTORES | Usa NOSSOS bancos? | 🎯 COMO USAMOS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | VALLEZ_BUS_UCLM_DATASET_2025 | VALLEZ (2025) | Terceiro Banco (Espanha) | 2025 | **BUS-UCLM** (Univ. de Castilla-La Mancha — 264 lesões) | 1. Nature Scientific Data; <br> 2. PubMed (PMID 39934113) | [🔗 10.1038/s41597-025-04562-3](https://doi.org/10.1038/s41597-025-04562-3) | N=264 lesões (dataset puro; não traz ACC/AUC). | Python + QuPath (anotação) | ❌ NÃO | **Tabela Comparativa de 3 Datasets da seção 2.1**: mostra que BUS-BRA (1.875) é o MAIOR dos 3 recentes, e o ÚNICO com folds 5/10 padronizados oficiais. |

---

## 🟠 GRUPO 3 — Trabalhos Correlatos METODOLÓGICOS (2024–2026) — justificam baselines Item 3

| # | ID (.py) | Autor (Ano) | Tipo de ref | Ano | 📌 Nome da base USADA NO ARTIGO | 🔍 Fonte de RECUPERAÇÃO / BIBLIOTECA CONSULTADA | DOI / ISBN Oficial | Métricas REPORTADAS | Software AUTORES | Usa NOSSOS bancos? | 🎯 COMO USAMOS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | BIANCONI_BREAST_ENSEMBLE_2025 | BIANCONI (2025) | Metodologia (Ensemble) | 2025 | 3 bancos: <br> 1. ✅ **Breast-LesionsUSG** (NOSSOS 252!!); <br> 2. BUSBREAST Turquia (232); <br> 3. UDIAT Barcelona (281) | 1. SAGE Journals (Ultrasonic Imaging); <br> 2. GitHub público: `bianconif/bus_ensemble_classification` | [🔗 10.1177/01617346251362168](https://doi.org/10.1177/01617346251362168) | Breast 252 (3-fold CV): <br> CNN individuais → **ACC 77.4% a 83.6%** <br> Ensemble product-rule → **ACC 87.5%** (melhor resultado do paper) | PyTorch + scikit-learn + 19 famílias de handcrafted features | ⚠️ PARCIAL (1/3 de bancos = nosso Breast) | **Comparador DIRETO Item 3 no Breast-LesionsUSG** — nosso baseline DenseNet121 deve ficar entre 83.6% (CNN individual) e 87.5% (ensemble). |
| 5 | WEN_DENSENET_VIT_2025 | WEN (2025) | Metodologia (Comparação CNN vs ViT) | 2025 | 2 bancos: <br> 1. BUSI (Al-Dhabyani) — 3.049 imagens; <br> 2. GDPH&SYSUCC (coorte clínica fechada, China) | 1. Frontiers Media (Frontiers in Oncology); <br> 2. PubMed (PMID 40040727) | [🔗 10.3389/fonc.2025.1517278](https://doi.org/10.3389/fonc.2025.1517278) | 4 arq. testadas (imagem INTEIRA, SEM ROI). Confirmado: **DenseNet121 → AUC teste 0,93 (melhor)**. ⚠️ Ordem dos outros 3 (ResNet50/EffB0/ViT) **não confirmada** — `referencias_bibliograficas.py` registra "DenseNet > ViT > ResNet > EffB0", mas os AUCs individuais (0,88/0,87/0,85) não puderam ser verificados na fonte; havia contradição entre as duas versões do dado. Verificar no PDF antes de citar a ordem completa. | PyTorch (Transfer Learning ImageNet) + Grad-CAM | ❌ NÃO | **Justifica Baseline 2 do Item 3 (DenseNet121 primeiro)** — este é o dado confirmado: DenseNet121 foi a melhor arquitetura SEM ROI no paper. Usamos isso como justificativa; não afirmar a posição exata de ResNet/ViT/EffB0 sem conferir o artigo. |
| 6 | KOSHY_HEDNET_ENSEMBLE_2026 | KOSHY (2026) | Metodologia (Ensemble + Fusion) | jan/2026 | 3 bancos: <br> 1. BUSI (780); <br> 2. BUS-UCLM (Vallez 2025); <br> 3. UDIAT | Frontiers Media (Frontiers in Artificial Intelligence) | [🔗 10.3389/frai.2025.1672488](https://doi.org/10.3389/frai.2025.1672488) | BUS-UCLM: <br> EffB7+Dense121+ConvNeXT + XGB + SoftVote → **ACC 90.51%** / **AUC 96.23%** (estado-da-arte 2026) | PyTorch + XGBoost + SHAP + Grad-CAM | ❌ NÃO | **Justifica Baseline 5 do Item 3 (Ensemble Dense121+EffB0 + XGB fusion)** — nosso ensemble é o mesmo estilo do HED-Net, só com 2 arq. ao invés de 3. |
| 7 | WEI_VIT_BIRADS_2024 | WEI (2024) | Metodologia (Pré-processamento + ViT) | 2024 | 4 bancos públicos mistos (D1–D4, total 14.382 imagens BI-RADS 2–6) | ScienceDirect / SAGE (International Journal of Multiphysics) | [🔗 10.21152/1750-9548.18.2.32](https://doi.org/10.21152/1750-9548.18.2.32) | ViT-B/16 + CLAHE (class. BI-RADS multinomial): <br> **ACC 94.57%** / **PREC 94.11%** / **F1 94.29%** <br> (sem CLAHE: ACC 88.3% → **diferença +6.2pp**) | PyTorch (ViT TL ImageNet) + OpenCV CLAHE clip=2 tile 8×8 | ❌ NÃO | **Justifica 2 etapas NOSSAS:** <br> (1) Pipeline 1f CLAHE (preproc 4 passos — usamos exatamente os mesmos parâmetros: clip=2 tile 8×8) <br> (2) Baseline 4 Item 3 (ViT-B/16 + TL ImageNet). |
| 8 | YE_INTEGRATED_BIRADS4A_2025 | YE (2025) | Metodologia (Multimodal) | dez/2025 | 3 coortes clínicas FECHADAS chinesas (n=1.297 treino, 317 val, 248 teste) — só BI-RADS 4A com histopatologia | 1. AME Medical (Quant Imaging Med Surg); <br> 2. PubMed Central (PMC12939200) | [🔗 10.21037/qims-2025-1463](https://doi.org/10.21037/qims-2025-1463) | Modelo integrado (DL+Radiômica+Clínicos LightGBM): <br> AUC treino 0.938 / val 0.870 / **externo 0.861** <br> DL Puro AUC 0.746 → **diferença +11.5pp** | PyTorch + LightGBM + scikit-learn + PyRadiomics | ❌ NÃO | **Justifica Baseline 6 do Item 3 (LightGBM multimodal)** — fundir features CNN + BI-RADS + idade + descritores clínicos do Breast (nossa CSV já tem tudo isso). |
| 14 | LI_VIT_MULTIMODAL_2025 | LI (2025) | Metodologia (ViT Multimodal) | 2025 | Coorte multicêntrica própria: 1.065 pacientes, 3.315 imagens (603 pacientes p/ treino) | 1. PubMed (PMID 39862564); <br> 2. International Journal of Medical Informatics (Elsevier) | [🔗 10.1016/j.ijmedinf.2025.105793](https://doi.org/10.1016/j.ijmedinf.2025.105793) | Fusão multimodal ViT (imagem+radiômica+clínico): <br> **AUC 0,994** (dataset primário) <br> AUC 0,942 / 0,945 (2 coortes externas) | ViT (arquitetura não detalhada no resumo) | ❌ NÃO | **Achado na busca complementar do item 2 (PubMed, 2026-08).** 3ª variante de fusão multimodal — complementa Wen 2025 (ViT single-modal) e Ye 2025 (multimodal não-ViT); reforça o Baseline 3 opcional (multimodal) do Item 3. |
| 15 | BRUNO_DUALSTAGE_2025 | BRUNO (2025) | Metodologia (Segmentação + Classificação) | nov/2025 | Não especificado no resumo público (framework modular, testado em bancos públicos de US mamário) | 1. PubMed (PMID 41249662); <br> 2. Journal of Medical Systems (Springer) | [🔗 10.1007/s10916-025-02298-6](https://doi.org/10.1007/s10916-025-02298-6) | Pipeline de 2 estágios (segmenta → classifica): <br> Segmentação: DeepLabV3+/ResNet34 (melhor) <br> Classificação: **EfficientNet-B0 e MobileNetV3-Small** (melhores) | PyTorch (DeepLabV3+, EfficientNet-B0, MobileNetV3) | ❌ NÃO | **Achado na busca complementar do item 2 (PubMed, 2026-08).** Confirma de forma independente a escolha do EfficientNet-B0 como Baseline 3 do Item 3 — outro grupo chegou à mesma arquitetura pro mesmo tipo de tarefa. |
| 16 | ZHOU_VIT_DISTILL_2024 | ZHOU (2024) | Metodologia (Ensemble ViT + Destilação) | jan/2024 | BUSI (Al-Dhabyani) — imagens single-view B-mode | 1. ScienceDirect (Academic Radiology); <br> 2. Confirmado via busca direta independente | [🔗 10.1016/j.acra.2023.08.006](https://doi.org/10.1016/j.acra.2023.08.006) | Ensemble de 10 ViT: **AuROC 0,977** / AuPRC 0,965 (teste). ViT destilado (1 modelo leve): AuROC 0,972 / AuPRC 0,960 — quase igual ao ensemble, muito mais barato | PyTorch (ensemble ViT + destilação de conhecimento) | ❌ NÃO | **Achado via ScienceDirect/LeapSpace (busca assistida por IA da usuária, 2026-08) + confirmado de forma independente.** Justifica extensão futura do Baseline 5 (Ensemble): destilar num modelo único leve sem perder desempenho. |
| 17 | YANG_RADIOMICS_BIRADS4_2024 | YANG (2024) | Metodologia (Radiômica DL, BI-RADS 4) | 2024 | 382 pacientes (183 benignas / 199 malignas), BI-RADS 4, confirmadas por biópsia/patologia | 1. ScienceDirect (Nature/Scientific Reports); <br> 2. Confirmado parcialmente via busca direta independente | [🔗 10.1038/s41598-024-83347-x](https://doi.org/10.1038/s41598-024-83347-x) | Modelo CLDLR (clínico + radiômica DL): **AUC 0,988** (treino, confirmado). ⚠️ AUC de teste e comparação exata com radiologistas **não confirmados** no texto completo — conferir antes de citar | Não detalhado no resumo consultado | ❌ NÃO | **Achado via ScienceDirect/LeapSpace (busca assistida por IA da usuária, 2026-08) + confirmado parcialmente.** Complementa Ye 2025 (BI-RADS 4A) com recorte BI-RADS 4 mais amplo — relevante pros itens 5/6 do enunciado (explicabilidade e comparação com radiologistas). |

---

## 🔎 Metodologia da busca complementar (2026-08-11 e 2026-08-12)

Além das 13 referências levantadas em sessão anterior, foi feita uma busca documentada em múltiplas bases pra checar cobertura e ver se apareceria algo novo relevante:

| Base | String de busca | Resultado |
|---|---|---|
| PubMed | `"breast ultrasound" AND "deep learning" AND (benign AND malignant)` | Dezenas de resultados 2024-2026 (área muito ativa) — 2 novos itens relevantes adicionados (refs 14 e 15) |
| Google Scholar (busca geral) | `"breast ultrasound" "deep learning" benign malignant classification` | Confirma o mesmo conjunto de trabalhos recentes do PubMed, nenhum achado exclusivo adicional |
| Cochrane Library | `breast ultrasound artificial intelligence deep learning classification` | **0 resultados diretamente relevantes** — esperado: Cochrane é focado em revisões sistemáticas de intervenção clínica, não em métodos de IA/CS |
| LILACS / BVS | `ultrassom mama aprendizado profundo classificação benigno maligno` | **0 resultados com deep learning** — só literatura clínica tradicional de US mamário (2008–2016), sem IA |
| Web of Science | — | Não acessível (base paga, exige login institucional) |
| ScienceDirect (LeapSpace, busca assistida por IA da usuária) | `"breast ultrasound" "deep learning" benign malignant classification` | 8 referências retornadas (2019-2025); 1 duplicata na própria saída da ferramenta; 2 novos itens relevantes e verificados de forma independente adicionados (refs 16 e 17) — os demais já estavam cobertos ou fora da janela 2024-2026 |

O resultado zero em Cochrane/LILACS não é falha de busca — é evidência de que este é um tópico de Ciência da Computação/Engenharia aplicada à saúde, e não um tópico de revisão sistemática clínica tradicional. Documentar isso mostra abrangência da busca, mesmo sem retorno nessas 2 bases. A busca via LeapSpace/ScienceDirect é ela mesma um resumo gerado por IA — por isso os 2 achados novos foram conferidos numa busca direta independente antes de entrar na tabela (e um deles, Yang 2024, ficou com uma ressalva porque nem tudo pôde ser confirmado).

---

## 🔵 GRUPO 4 — Referências BASE (Fundamentação)

| # | ID (.py) | Autor (Ano) | Tipo de ref | Ano | 📌 Nome da base USADA NO ARTIGO | 🔍 Fonte de RECUPERAÇÃO / BIBLIOTECA CONSULTADA | DOI / ISBN Oficial | Métricas REPORTADAS | Software AUTORES | Usa NOSSOS bancos? | 🎯 COMO USAMOS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 9 | VIRMANI_REVIEW_CAD_2022 | VIRMANI & AGARWAL (2022) | **Survey / Revisão Sistemática** | 2022 | NÃO USA base específica — Revisão de 60+ artigos publicados 2000–2021 sobre classificação B/M em USG mama. | Springer Link (Archives of Computational Methods in Engineering) | [🔗 10.1007/s11831-021-09629-0](https://doi.org/10.1007/s11831-021-09629-0) | Não tem métricas — é survey. Delimita que em 2021 o estado-da-arte AUC média ≈ 0.88 em BUSI. | N/A (artigo de revisão) | ❌ NÃO | **Introdução do trabalho + Tabela Lacunas L1-L5.** Esta revisão define a fronteira do conhecimento até 2021; o NOSSO levantamento (Item 2) cobre a janela **PÓS-VIRMANI (2024-2026)**. |
| 10 | ACR_BIRADS_5ED_2013 | ACR (2013) | **Diretriz Clínica (Livro)** | 2013 | NÃO USA base de imagens — **Léxico oficial global** para laudos de mama (BI-RADS categorias, descritores, faixas de risco). | Site oficial American College of Radiology (ACR) + ISBN físico do livro-guia | **ISBN 978-1-55903-863-8** (não tem DOI; link: [acr.org/BIRADS](https://www.acr.org/Clinical-Resources/Reporting-and-Data-Systems/BI-RADS)) | Faixas de risco esperadas (malignidade): <br> 2 = <2% · 3 = <2% · **4 = 9 a 95%** · 4a=10% · 4b=50% · 4c=80% · 5 = ≥95% | N/A (guia clínico) | ❌ NÃO | **Duas justificativas:** <br> (1) Harmonização da CSV: 4a/4b/4c → categoria 4 (única); <br> (2) Prova que o nosso gradiente BI-RADS encontrado no EDA (1.7% → 6.2% → 59.6% → 95.1%) está **dentro do esperado pela diretriz clínica oficial**. |

---

## 🟣 GRUPO 5 — EXTRAS (Justificativas Item 3.5; NÃO entram nas 10 refs obrigatórias por serem pré-prints)

> **Nota:** os 3 artigos abaixo (Zhao, Nasiri-Sarvi, Al-Tam) foram confirmados como reais — título, autores e tema batem com o DOI/arXiv ID informado. Os valores exatos de AUC/ACC citados (0,977 / 95,2% / 0,968) **não foram confirmados** (estão no texto completo, fora do meu acesso) — use com a mesma cautela: confirme antes de citar o número exato num anexo.

| # | Autor (Ano) | Tipo de ref | Ano | 📌 Nome da base USADA NO ARTIGO | 🔍 Fonte de RECUPERAÇÃO / BIBLIOTECA CONSULTADA | DOI Oficial | Métricas REPORTADAS | Software AUTORES | Usa NOSSOS bancos? | 🎯 COMO USAMOS |
|---|---|---|---|---|---|---|---|---|---|---|
| 11 | ZHAO (2024) | Extra (pré-print arXiv) | 2024 | BUSI (3.049) | arXiv.org Cornell (eess.IV) | [🔗 10.48550/arXiv.2407.19316](https://doi.org/10.48550/arXiv.2407.19316) | AResNet-ViT híbrido → **AUC 0.977** (BUSI) | PyTorch (ResNet + ViT convolucional 100×100 patches) | ❌ NÃO | **Justifica arquitetura HÍBRIDA CNN+Transformer (Item 3.5 extensão futura).** |
| 12 | NASIRI-SARVI (2024) | Extra (pré-print arXiv) | 2024 | BUSI + BreastMNIST | arXiv.org Cornell (cs.CV) | [🔗 10.48550/arXiv.2407.03552](https://doi.org/10.48550/arXiv.2407.03552) | Vision Mamba → ACC 95.2% (BUSI, 5-fold) | PyTorch (VMamba / State Space Models) | ❌ NÃO | **Justifica extensão futura (Item 4 FVP): Mamba-S6 é mais leve que ViT.** |
| 13 | AL-TAM (2026) | Extra (Revisado · Diagnostics MDPI) | fev/2026 | 4 bancos (BUSI, BUS-UCLM, UDIAT, BHND) | MDPI + PubMed Central (PMC11876547) | [🔗 10.3390/diagnostics16040622](https://doi.org/10.3390/diagnostics16040622) | Ensemble Transformer → **AUC médio 0.968** (4 bancos) | PyTorch (3 ViTs + SHAP) | ❌ NÃO | **Confirma tendência 2026: Ensemble + Interpretabilidade (SHAP/Grad-CAM) é direção correta.** |

---

## 📊 Resumo Estatístico de Consistência (17 refs × 12 colunas)

| Pergunta | Resposta numérica com prova |
|---|---|
| Total de referências | **17** (10 obrigatórias + 3 extras + 4 da busca complementar) |
| • Artigos de dataset oficiais | 2 refs (12%) |
| • Artigos de metodologia (baselines) | 9 refs (53%) |
| • Revisão sistemática + diretriz clínica | 2 refs (12%) |
| • Extras / justificativa futura | 4 refs (24%) |
| Referências QUE USAM NOSSOS bancos (BUS-BRA ou Breast) | **3 refs de 17 (18%):** <br> 1. GÓMEZ-FLORES (2024) → 100% BUS-BRA <br> 2. PAWŁOWSKA (2024) → 100% Breast <br> 3. BIANCONI (2025) → 33% (1/3 bancos = nosso Breast) |
| Bibliotecas / plataformas diferentes consultadas | **13 fontes no total:** PubMed · PMC · Wiley · Nature · SAGE · Frontiers · AME · Springer · ScienceDirect (incl. LeapSpace) · TCIA · Zenodo · GitHub · arXiv |
| Tipo de justificativa no nosso trabalho: <br> • Pré-processamento (CLAHE, 4 passos) <br> • Baselines Item 3 (6 níveis) <br> • Comparação direta de métricas <br> • Fundamentação clínica (BI-RADS) | 1 ref (WEI 2024) <br> 8 refs (WEN · KOSHY · BIANCONI · YE · LI · BRUNO · ZHOU · YANG) <br> 3 refs (GÓMEZ-FLORES · PAWŁOWSKA · BIANCONI) <br> 2 refs (ACR · VIRMANI) |
| DOIs oficiais permanentes (resolvíveis) | **16 de 17 refs têm DOI** <br> 1 ref só tem ISBN (ACR BI-RADS 2013 — livro físico) |
| Referências achadas na busca complementar multi-base (2026-08-11/12) | **4 de 17 (24%):** LI e BRUNO (via PubMed) + ZHOU e YANG (via ScienceDirect/LeapSpace, confirmados independentemente); Cochrane e LILACS não retornaram itens relevantes de IA/deep learning |

---

## 🎯 Como usar ESTA TABELA no seu TCC / Trabalho Final (.docx):

1.  **Copiar TABELA INTEIRA:**
    *   Abra este arquivo no VS Code → selecione todo o bloco entre `---` do GRUPO 1 até `---` do GRUPO 4 → **Cmd+C** → **Cmd+V** no Word → opção **"Colar → Manter formatação de origem"**.
2.  **Referências bibliográficas no final (última página do Word):**
    *   ⚠️ O arquivo `simulados/DOIs_todas_referencias.md` citado aqui **não existe** no projeto. Para gerar a lista ABNT pronta, rode `python scripts/referencias_bibliograficas.py` (ou `imprimir_referencias_ordenadas_por_ano()`) — a função já produz as citações formatadas em ordem alfabética a partir dos dados reais cadastrados.
3.  **Anexar como Anexo A (opcional, mas impressiona a banca):**
    *   Coloque esta tabela COMPLETA de 17 linhas × 12 colunas como Anexo A do trabalho. A banca consegue ver em 10 segundos o que cada referencia faz e por que ela está lá.
