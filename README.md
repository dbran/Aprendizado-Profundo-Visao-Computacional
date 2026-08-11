# Aprendizado-Profundo_visao-Computacional
Trabalho de aprendizado profundo em visão computacional
usando os bancos BUS-BRA e Breast-LesionsUSG

# Instruções para o trabalho
I) Objetivo: Desenvolver modelos binários para determinação da malignidade de tumores
a partir de imagens de US de mama.

II) Dados:
- BUS-BRA (https://pubmed.ncbi.nlm.nih.gov/37937827/): Publicado em 2024, o
  banco contém 1875 imagens coletadas por quatro equipamentos de ultrassom no
  Instituto Nacional de Câncer (Rio de Janeiro). Os casos incluem tumores com
  confirmação por biópsia, classificados por uma ultrassonografista sênior segundo
  o sistema BI-RADS (categorias 2 a 5). O mesmo profissional delimitou
  manualmente as lesões para gerar as segmentações de referência.
  https://zenodo.org/records/8231412 - dados
  PMID: 37937827 DOI: 10.1002/mp.16812
- Breast-LesionsUSG (https://www.cancerimagingarchive.net/collection/breast-lesions-usg/):
  Publicado em 2024, contém 256 exames de ultrassom mamário com 266 lesões
  segmentadas (benignas e malignas), todas confirmadas por biópsia ou
  acompanhamento clínico. As imagens foram anotadas manualmente por um
  radiologista experiente em ultrassom mamário segundo os descritores BI-RADS e
  delimitação manual da lesão.

III) Tarefas:
1) Pré-processamento e análise exploratória dos dados:
   a. Organizar os dados usando o Python
   b. Remover imagens sem tumor de ambos os bancos
   c. Avaliar as variáveis disponíveis e sua relação com a saída esperada.
   d. Avaliar o balanceamento.
   e. Qualidade dos dados (resolução das imagens, presença de artefatos, etc)
   f. Aplicar e avaliar pré-processamento (se julgar necessário).
2) Levantamento e organização de trabalhos similares da literatura. Indicar
potenciais trabalhos de referência 
## Checklist de execução (por banco e conjunto)

Cada item da Tarefa 1 deve ser cumprido em três níveis:
BUS-BRA isoladamente, Breast-LesionsUSG isoladamente e base unificada
(ambos os bancos juntos).

| Item | Tarefa | BUS-BRA | Breast-LesionsUSG | Conjunto | Arquivos / evidências |
|------|--------|---------|-------------------|----------|-----------------------|
| 1a | Organizar os dados usando o Python | ✅ | ✅ | ✅ | `data/processed/bus_bra_organized.csv`, `data/processed/breast_lesions_usg_organized.csv`, `data/processed/trabalho_dados_organizados.csv` + `scripts/organizar_bus_bras.py`, `scripts/organizar_breast_lesions.py` |
| 1b | Remover imagens sem tumor de ambos os bancos | ✅ | ✅ | ✅ | `data/processed/bus_bra_tumor_only.csv` (1875 linhas), `data/processed/breast_lesions_usg_tumor_only.csv` (252 linhas, 4 casos `normal` removidos), `data/processed/trabalho_dados_tumor_only.csv` (2127 linhas) + `*_valid_images.csv` de cada dataset |
| 1c | Avaliar as variáveis disponíveis e sua relação com a saída esperada | ✅ | ✅ | ✅ | Scripts: `scripts/eda_bus_bra.py`, `scripts/eda_breast_lesions_usg.py`, `scripts/eda_combined.py` + helpers em `scripts/eda_utils.py`. Saídas em `reports/eda/`: relatórios `.txt`, tabelas `.csv` e gráficos `.png` para BI-RADS, descritores BI-RADS, histologia, clínicos, device, size, age e dataset. Destaques do conjunto: BI-RADS (chi2 ≈ 1007, p ≈ 4,58e-218), dataset (p ≈ 0,046), age no Breast-LesionsUSG e taxa de malignidade por categoria BI-RADS (2: 1,7%; 3: 6,2%; 4: 59,6%; 5: 95,1%). |
| 1d | Avaliar o balanceamento | ✅ | ✅ | ✅ | BUS-BRA: benigno=1268 (67,6%) / maligno=607 (32,4%); Breast-LesionsUSG: benigno=154 (61,1%) / maligno=98 (38,9%); Conjunto: benigno=1422 (66,9%) / maligno=705 (33,1%). Contagens computadas em `*_tumor_only.csv` |
| 1e | Qualidade dos dados (resolução, artefatos, etc.) | ✅ | ✅ | ✅ | Scripts: `scripts/quality_bus_bra.py`, `scripts/quality_breast_lesions_usg.py`, `scripts/quality_combined.py` + helpers em `scripts/quality_utils.py` (PIL/OpenCV/NumPy). Métricas por imagem: width/height/aspect, estatísticas de intensidade, borda vs. centro, densidade de gradiente, proporção de lesão, 10 flags (missing/corrupt, mascara vazia, tumor tiny/huge, borda constante, baixo contraste e centro com baixa variância). Relatórios em `reports/quality/{bus_bra,breast_lesions_usg,combined}/`. Resultados atuais: 0 missing/corrupt, 0 mascaras vazias, 0 corrupts, 0 tiny/huge; BUS-BRA: mediano 286×383 px, fração mediana de lesão ≈ 6,2% e 41 imagens com baixo contraste (2,2%); Breast-LesionsUSG: mediano 545×537 px, fração mediana de lesão ≈ 4,9% e 0 flags. |
| 1f | Aplicar e avaliar pré-processamento | ✅ | ✅ | ✅ | Pipeline em `scripts/preprocess_utils.py`: (1) crop quadrado por máscara com margem (0,15× lado do bbox), (2) CLAHE (clip=2, tile=8×8), (3) resize/pad quadrado para 256×256 (INTER_AREA na imagem, INTER_NEAREST na máscara e padding preto centralizado), (4) normalização por imagem (0–255). Scripts de dataset: `scripts/preprocess_bus_bra.py` e `scripts/preprocess_breast_lesions_usg.py`. Avaliação conjunta em `scripts/preprocess_combined_eval.py`. Saídas em `data/preprocessed/{bus_bra,breast_lesions_usg}/{images,masks}/` e metadados CSV; relatórios em `reports/preprocessing/{bus_bra,breast_lesions_usg,combined}/`. Resultados: BUS-BRA (1875 imagens, 1875 máscaras) ΔIQR ≈ 27, Δdyn(P90) ≈ 56, fração mediana de lesão de 6,2% → 26,0%; Breast-LesionsUSG (252 imagens, 252 máscaras) ΔIQR ≈ 30, Δdyn(P90) ≈ 66, fração mediana de lesão de 4,9% → 27,8%. Conjunto: ΔIQR ≈ 24, Δdyn(P90) ≈ 50,7, Δstd ≈ 14,4, Δmask_fraction ≈ +0,18. |

## Convenções do projeto
- Utilitários compartilhados ficam em `scripts/common_utils.py`, `scripts/eda_utils.py`, `scripts/quality_utils.py` e `scripts/preprocess_utils.py`.
- Scripts de organização de dados ficam em `scripts/organizar_*.py`.
- Scripts de inspeção / EDA ficam em `scripts/inspect_*.py` e `scripts/eda_*.py`.
- Scripts de qualidade de imagem ficam em `scripts/quality_*.py`.
- Scripts de pré-processamento ficam em `scripts/preprocess_*.py`.
- Saídas de processamento (tabelas organizadas) são salvas em `data/processed/`.
- Saídas de imagens e máscaras pré-processadas são salvas em `data/preprocessed/{dataset}/images/` e `data/preprocessed/{dataset}/masks/`.
- Saídas de EDA são salvas em `reports/eda/{bus_bra,breast_lesions_usg,combined}/`.
- Saídas de qualidade são salvas em `reports/quality/{bus_bra,breast_lesions_usg,combined}/`.
- Saídas de pré-processamento (métricas e figuras) são salvas em `reports/preprocessing/{bus_bra,breast_lesions_usg,combined}/`.
- Nomenclatura: o estado neutro (sem movimento) é chamado de `no_move`.