# -*- coding: utf-8 -*-
"""
Arquivo de centralizacao de referencias bibliograficas do projeto
(Tarefa 2 do trabalho).

Convenção:
- Cada obra recebe um ID único curto (ex.: "BUS_BRA_DATASET_2024").
- Campos obrigatórios: tipo, titulo, autores, ano, veiculo, doi, url,
  como_usar (frase curta explicando onde esta referencia e citada no
  texto do trabalho academico).
- Campos opcionais: pmid, isbn, zenodo, tcia, github_py, pdf_url.

Como usar este arquivo:
    from referencias_bibliograficas import REFERENCES, BUSCA_POR_TEMA
    ref = REFERENCES["BIANCONI_BREAST_ENSEMBLE_2025"]
    print(ref["citacao_bibliografica_abnt"])   # formatacao pronta
    refs_usg_mama = BUSCA_POR_TEMA["classificacao_binaria_usg_mama"]
"""

# =====================================================================
# 1. BANCOS DE DADOS OFICIAIS (CITACAO OBRIGATORIA SEMPRE QUE USAR)
# =====================================================================
REFERENCES = {

    "BUS_BRA_DATASET_2024": {
        "id": "BUS_BRA_DATASET_2024",
        "tipo": "Artigo de Dataset (Journal)",
        "titulo": "BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems",
        "autores": [
            "Wilfrido Gómez-Flores",
            "Maria Julia Gregorio-Calas",
            "Wagner Coelho de Albuquerque Pereira",
        ],
        "ano": 2024,
        "veiculo": "Medical Physics",
        "volume": 51,
        "numero": 4,
        "paginas": "3110-3123",
        "doi": "10.1002/mp.16812",
        "pmid": "37937827",
        "url_oficial": "https://doi.org/10.1002/mp.16812",
        "zenodo": "10.5281/zenodo.8231412",
        "github_py": "https://github.com/wgomezf/BUS-BRA",
        "n_casos_validos_nosso_trabalho": 1875,
        "como_usar": (
            "Sempre que descrever o BUS-BRA (secao Dados, Metodologia ou "
            "Resultados). Citar como fonte do banco de dados brasileiro."
        ),
        "citacao_bibliografica_abnt": (
            "GÓMEZ-FLORES, W.; GREGORIO-CALAS, M. J.; COELHO DE ALBUQUERQUE "
            "PEREIRA, W. BUS-BRA: A breast ultrasound dataset for assessing "
            "computer-aided diagnosis systems. Medical Physics, v. 51, n. 4, "
            "p. 3110-3123, 2024. DOI 10.1002/mp.16812."
        ),
    },

    "BREAST_LESIONS_USG_DATASET_2024": {
        "id": "BREAST_LESIONS_USG_DATASET_2024",
        "tipo": "Artigo de Dataset (Nature Scientific Data)",
        "titulo": (
            "Curated benchmark dataset for ultrasound based breast lesion analysis"
        ),
        "autores": [
            "Anna Pawłowska",
            "Anna Ćwierz-Pieńkowska",
            "Agnieszka Domalik",
            "Dominika Jaguś",
            "Piotr Kasprzak",
            "Rafał Matkowski",
            "Łukasz Fura",
            "Andrzej Nowicki",
            "Norbert Żołek",
        ],
        "ano": 2024,
        "veiculo": "Scientific Data (Nature)",
        "volume": 11,
        "artigo": 148,
        "doi": "10.1038/s41597-024-02984-z",
        "pmid": "38297002",
        "pmcid": "PMC10830496",
        "tcia_collection": "Breast-Lesions-USG",
        "tcia_doi": "10.7937/9WKK-Q141",
        "github_py": "https://github.com/best-ippt-pan-pl/BrEaST",
        "n_casos_validos_nosso_trabalho": 252,
        "como_usar": (
            "Sempre que descrever o Breast-LesionsUSG. Citar o artigo principal "
            "(Sci Data) e, em secao de Dados, complementar com o TCIA DOI "
            "quando mencionar o repositorio de imagens."
        ),
        "citacao_bibliografica_abnt": (
            "PAWŁOWSKA, A. et al. Curated benchmark dataset for ultrasound "
            "based breast lesion analysis. Scientific Data, v. 11, art. 148, "
            "2024. DOI 10.1038/s41597-024-02984-z."
        ),
    },

    # =====================================================================
    # 2. TRABALHOS CORRELATOS (QUE USAM BANCOS SIMILARES DE USG MAMA)
    # =====================================================================

    "BIANCONI_BREAST_ENSEMBLE_2025": {
        "id": "BIANCONI_BREAST_ENSEMBLE_2025",
        "tipo": "Artigo (Journal - Ultrasonic Imaging)",
        "titulo": (
            "Experimental Assessment of Conventional Features, CNN-Based "
            "Features and Ensemble Schemes for Discriminating Benign Versus "
            "Malignant Lesions on Breast Ultrasound Images"
        ),
        "autores": [
            "Francesco Bianconi",
            "Muhammad Usama Khan",
            "Hongbo Du",
            "Sabah Jassim",
        ],
        "ano": 2025,
        "mes_publicacao": 8,
        "veiculo": "Ultrasonic Imaging (SAGE)",
        "volume": 47,
        "numero": 6,
        "doi": "10.1177/01617346251362168",
        "github_py": "https://github.com/bianconif/bus_ensemble_classification",
        "datasets_usados": [
            "(1) Breast-LesionsUSG 252 casos (154B/98M) — NOSSO MESMO BANCO!",
            "(2) Dataset BUSBREAST 232 casos",
            "(3) Dataset UDIAT 281 casos",
        ],
        "resultados_chave": (
            "CNN features 77.4-83.6% ACC individuais; Ensemble product/sum "
            "rule atingiu 80.2-87.5% ACC no Breast-LesionsUSG e bancos c/ 3-fold CV."
        ),
        "como_usar": (
            "Na secao Trabalhos Relacionados, comparar com nosso baseline. "
            "Especialmente relevante: este artigo usa EXATAMENTE o mesmo "
            "Breast-LesionsUSG (n=252) da nossa base. Nosso resultado de "
            "baseline binario deve ser comparado a 80.2% ACC de ensemble CNN."
        ),
        "citacao_bibliografica_abnt": (
            "BIANCONI, F. et al. Experimental Assessment of Conventional "
            "Features, CNN-Based Features and Ensemble Schemes for "
            "Discriminating Benign Versus Malignant Lesions on Breast "
            "Ultrasound Images. Ultrasonic Imaging, v. 47, n. 6, 2025. "
            "DOI 10.1177/01617346251362168."
        ),
    },

    "WEN_DENSENET_VIT_2025": {
        "id": "WEN_DENSENET_VIT_2025",
        "tipo": "Artigo (Frontiers in Oncology)",
        "titulo": (
            "Identification of benign and malignant breast nodules on "
            "ultrasound: comparison of multiple deep learning models and "
            "model interpretation"
        ),
        "autores": [
            "Xi Wen",
            "Hao Tu",
            "Bingyang Zhao",
            "Wenbo Zhou",
            "Zhuo Yang",
            "Lijuan Li",
        ],
        "ano": 2025,
        "veiculo": "Frontiers in Oncology",
        "volume": 15,
        "artigo": 1517278,
        "doi": "10.3389/fonc.2025.1517278",
        "pmid": "40040727",
        "datasets_usados": [
            "BUSI (Al-Dhabyani et al.) — 3049 imagens",
            "GDPH&SYSUCC interno",
        ],
        "arquiteturas_testadas": [
            "DenseNet121",
            "ResNet50",
            "EfficientNet-B0",
            "Vision Transformer (ViT)",
        ],
        "resultados_chave": (
            "DenseNet121 SEM ROI (imagem completa) > ViT > ResNet > EffB0. "
            "AUC validacao = 0.94; AUC teste = 0.93 (p<0.01 vs demais). "
            "Grad-CAM mostrou foco correto na regiao do nódulo."
        ),
        "como_usar": (
            "Justificar a escolha de DenseNet121 como baseline para o Item 3 "
            "(nosso trabalho). Este artigo mostrou DenseNet superior a ViT "
            "para classificacao binaria em USG mama SEM ROIs anotadas."
        ),
        "citacao_bibliografica_abnt": (
            "WEN, X. et al. Identification of benign and malignant breast "
            "nodules on ultrasound: comparison of multiple deep learning "
            "models and model interpretation. Frontiers in Oncology, v. 15, "
            "art. 1517278, 2025. DOI 10.3389/fonc.2025.1517278."
        ),
    },

    "KOSHY_HEDNET_ENSEMBLE_2026": {
        "id": "KOSHY_HEDNET_ENSEMBLE_2026",
        "tipo": "Artigo (Frontiers in AI)",
        "titulo": (
            "HED-Net: a hybrid ensemble deep learning framework for breast "
            "ultrasound image classification"
        ),
        "autores": [
            "Soumya Sara Koshy",
            "L. Jani Anbarasi",
            "Modigari Narendra",
            "Rabindra Kumar Singh",
        ],
        "ano": 2026,
        "mes_publicacao": 1,
        "veiculo": "Frontiers in Artificial Intelligence",
        "volume": 8,
        "artigo": 1672488,
        "doi": "10.3389/frai.2025.1672488",
        "arquiteturas": [
            "EfficientNet-B7 (locais, depthwise)",
            "DenseNet121 (estruturas, coneccoes densas)",
            "ConvNeXt-Tiny (grande kernel, globais)",
            "Fusion XGBoost + Soft Voting ensemble",
        ],
        "datasets_usados": ["BUSI", "BUS-UCLM (Vallez 2025)", "UDIAT"],
        "resultados_chave": (
            "BUS-UCLM: ACC 90.51%, AUC 96.23%. SHAP + Grad-CAM p/ explicabilidade."
        ),
        "como_usar": (
            "Como exemplo de estado-da-arte recente (2026) de ENSEMBLE de 3+ "
            "CNNs + Fusion boosting. Mostrar que nosso trabalho pode ser "
            "estendido para ensemble no Item 3.2."
        ),
        "citacao_bibliografica_abnt": (
            "KOSHY, S. S. et al. HED-Net: a hybrid ensemble deep learning "
            "framework for breast ultrasound image classification. Frontiers "
            "in Artificial Intelligence, v. 8, art. 1672488, jan. 2026. "
            "DOI 10.3389/frai.2025.1672488."
        ),
    },

    "WEI_VIT_BIRADS_2024": {
        "id": "WEI_VIT_BIRADS_2024",
        "tipo": "Artigo (International Journal of Multiphysics)",
        "titulo": (
            "Breast Ultrasound Image BI-RADS Classification Based on "
            "Vision Transformer"
        ),
        "autores": [
            "Yanbo Wei",
            "Junbo Ye",
            "Xiaofeng Li",
            "Yuanyuan Zhao",
            "Yanwei Wang",
        ],
        "ano": 2024,
        "veiculo": "International Journal of Multiphysics",
        "volume": 18,
        "numero": 2,
        "paginas": "32-39",
        "doi": "10.21152/1750-9548.18.2.32",
        "pre_processamento_usado": [
            "CLAHE (Contrast Limited Adaptive Histogram Equalization)",
            "Transfer Learning ImageNet",
        ],
        "resultados_chave": (
            "ViT transfer learning: ACC 94.57%, PREC 94.11%, F1 94.29% na "
            "classificacao BI-RADS multinomial. Superou DenseNet201, Xception, "
            "MobileNet e GoogLeNet em 2-6 pontos percentuais."
        ),
        "como_usar": (
            "Justificar o uso de CLAHE no nosso pre-processamento (item 1f). "
            "Este artigo de 2024 mostrou que combinar CLAHE + ViT leva a "
            "+6pp de ACC para classificacao BI-RADS multinomial."
        ),
        "citacao_bibliografica_abnt": (
            "WEI, Y. et al. Breast Ultrasound Image BI-RADS Classification "
            "Based on Vision Transformer. International Journal of "
            "Multiphysics, v. 18, n. 2, p. 32-39, 2024. "
            "DOI 10.21152/1750-9548.18.2.32."
        ),
    },

    "YE_INTEGRATED_BIRADS4A_2025": {
        "id": "YE_INTEGRATED_BIRADS4A_2025",
        "tipo": "Artigo (Quant Imaging Med Surg)",
        "titulo": (
            "Development and validation of an integrated model combining "
            "deep learning, radiomics, and clinical and breast ultrasound "
            "features for BI-RADS 4A lesion malignancy classification"
        ),
        "autores": [
            "Jieyi Ye",
            "Yue Xiong",
            "Yinting Chen",
            "Jiawei Pan",
            "Yide Qiu",
            "Yingyu Chen",
            "Zhuoru Luo",
            "Yingjia Li",
            "Weijun Huang",
        ],
        "ano": 2025,
        "mes_publicacao": 12,
        "veiculo": "Quantitative Imaging in Medicine and Surgery",
        "volume": 15,
        "numero": 12,
        "paginas": "5400-5418",
        "doi": "10.21037/qims-2025-1463",
        "resultados_chave": (
            "Modelo integrado (DL + Radiomica + Clinico LightGBM) AUC = 0.938 "
            "treino / 0.870 validacao / 0.861 externo. Superou DL puro e "
            "radiomica puro em >10pp de AUC para BI-RADS 4A. Reduz biopsias "
            "desnecessarias em 30%."
        ),
        "como_usar": (
            "Trabalho de extensao: mostrar que no Item 3.3 podemos ir alem "
            "da CNN e fundir metadados BI-RADS + idade (conforme nosso CSV) "
            "para melhorar AUC de categorias intermediarias."
        ),
        "citacao_bibliografica_abnt": (
            "YE, J. et al. Development and validation of an integrated model "
            "combining deep learning, radiomics, and clinical and breast "
            "ultrasound features for BI-RADS 4A lesion malignancy "
            "classification. Quantitative Imaging in Medicine and Surgery, "
            "v. 15, n. 12, p. 5400-5418, dez. 2025. DOI 10.21037/qims-2025-1463."
        ),
    },

    "LI_VIT_MULTIMODAL_2025": {
        "id": "LI_VIT_MULTIMODAL_2025",
        "tipo": "Artigo (International Journal of Medical Informatics)",
        "titulo": (
            "Vision transformer-based multimodal fusion network for "
            "classification of tumor malignancy on breast ultrasound: "
            "A retrospective multicenter study"
        ),
        "autores": [
            "Mengying Li", "Yin Fang", "Jiong Shao", "Yan Jiang",
            "Guoping Xu", "Xin-Wu Cui", "Xinglong Wu",
        ],
        "ano": 2025,
        "veiculo": "International Journal of Medical Informatics",
        "volume": 196,
        "artigo": 105793,
        "doi": "10.1016/j.ijmedinf.2025.105793",
        "pmid": "39862564",
        "datasets_usados": [
            "Coorte multicentrica propria: 1065 pacientes, 3315 imagens (603 pacientes p/ treino)",
        ],
        "resultados_chave": (
            "Fusao multimodal ViT (imagem + radiomica + clinico): AUC 0.994 "
            "(IC95% 0.988-0.999) no dataset primario; AUC 0.942 e 0.945 em "
            "2 coortes de teste externas independentes (TC1/TC2)."
        ),
        "como_usar": (
            "Encontrada na busca complementar (item 2, 2026-08) em PubMed. "
            "Complementa Wen 2025 (ViT single-modal) e Ye 2025 (multimodal "
            "nao-ViT): mostra uma 3a variante de fusao multimodal com ViT "
            "para justificar extensao do Item 3."
        ),
        "citacao_bibliografica_abnt": (
            "LI, M. et al. Vision transformer-based multimodal fusion "
            "network for classification of tumor malignancy on breast "
            "ultrasound: a retrospective multicenter study. International "
            "Journal of Medical Informatics, v. 196, art. 105793, 2025. "
            "DOI 10.1016/j.ijmedinf.2025.105793."
        ),
    },

    "BRUNO_DUALSTAGE_2025": {
        "id": "BRUNO_DUALSTAGE_2025",
        "tipo": "Artigo (Journal of Medical Systems)",
        "titulo": (
            "A Dual-stage Deep Learning Framework for Breast Ultrasound "
            "Image Segmentation and Classification"
        ),
        "autores": ["Pierangela Bruno", "Megan Macri", "Carmine Dodaro"],
        "ano": 2025,
        "mes_publicacao": 11,
        "veiculo": "Journal of Medical Systems",
        "doi": "10.1007/s10916-025-02298-6",
        "pmid": "41249662",
        "arquiteturas_testadas": [
            "Segmentacao: DeepLabV3+ (encoder ResNet34) - melhor resultado",
            "Classificacao: MobileNetV3-Small e EfficientNet-B0 - melhores resultados",
        ],
        "resultados_chave": (
            "Pipeline modular de 2 estagios (segmenta -> classifica). "
            "EfficientNet-B0 e MobileNetV3-Small foram os classificadores "
            "com melhor desempenho entre os testados."
        ),
        "como_usar": (
            "Encontrada na busca complementar (item 2, 2026-08) em PubMed. "
            "Confirma de forma INDEPENDENTE a escolha do EfficientNet-B0 "
            "como Baseline 3 do Item 3 (TODO.md) - outro grupo de pesquisa "
            "chegou a mesma arquitetura para o mesmo tipo de tarefa."
        ),
        "citacao_bibliografica_abnt": (
            "BRUNO, P.; MACRI, M.; DODARO, C. A Dual-stage Deep Learning "
            "Framework for Breast Ultrasound Image Segmentation and "
            "Classification. Journal of Medical Systems, nov. 2025. "
            "DOI 10.1007/s10916-025-02298-6."
        ),
    },

    "ZHOU_VIT_DISTILL_2024": {
        "id": "ZHOU_VIT_DISTILL_2024",
        "tipo": "Artigo (Academic Radiology)",
        "titulo": (
            "Distilling Knowledge From an Ensemble of Vision Transformers "
            "for Improved Classification of Breast Ultrasound"
        ),
        "autores": ["George Zhou", "Bobak Mosadegh"],
        "ano": 2024,
        "mes_publicacao": 1,
        "veiculo": "Academic Radiology",
        "volume": 31,
        "numero": 1,
        "paginas": "104-120",
        "doi": "10.1016/j.acra.2023.08.006",
        "datasets_usados": ["BUSI (Al-Dhabyani) - imagens single-view B-mode"],
        "resultados_chave": (
            "Ensemble de 10 ViT independentes: AuROC 0.977 / AuPRC 0.965 no "
            "teste (media dos ViT individuais: AuROC 0.958+-0.05). ViT "
            "destilado (1 unico modelo, leve): AuROC 0.972 / AuPRC 0.960 - "
            "quase igual ao ensemble completo, mas muito mais barato de "
            "rodar em produção."
        ),
        "como_usar": (
            "Encontrada via ScienceDirect/LeapSpace (busca assistida por IA "
            "do usuario, 2026-08) + confirmada de forma independente via "
            "busca direta (item 2). Justifica uma extensao futura do "
            "Baseline 5 (Ensemble): destilar o ensemble num unico modelo "
            "leve, mantendo quase o mesmo desempenho."
        ),
        "citacao_bibliografica_abnt": (
            "ZHOU, G.; MOSADEGH, B. Distilling Knowledge From an Ensemble "
            "of Vision Transformers for Improved Classification of Breast "
            "Ultrasound. Academic Radiology, v. 31, n. 1, p. 104-120, "
            "jan. 2024. DOI 10.1016/j.acra.2023.08.006."
        ),
    },

    "YANG_RADIOMICS_BIRADS4_2024": {
        "id": "YANG_RADIOMICS_BIRADS4_2024",
        "tipo": "Artigo (Scientific Reports)",
        "titulo": (
            "Deep learning radiomics on grayscale ultrasound images assists "
            "in diagnosing benign and malignant of BI-RADS 4 lesions"
        ),
        "autores": ["L. Yang", "N. Zhang", "J. Jia", "Z. Ma"],
        "ano": 2024,
        "veiculo": "Scientific Reports",
        "doi": "10.1038/s41598-024-83347-x",
        "datasets_usados": [
            "382 pacientes (183 lesoes benignas / 199 malignas), BI-RADS 4, "
            "confirmadas por biopsia/patologia clinica",
        ],
        "resultados_chave": (
            "Modelo CLDLR (clinico + radiomica de deep learning): AUC 0.988 "
            "(treino). Segundo o resumo consultado, superou radiologistas na "
            "avaliacao inicial - numero exato de AUC de teste e a comparacao "
            "quantitativa com os radiologistas NAO foram confirmados no "
            "texto completo (verificar antes de citar com precisao)."
        ),
        "como_usar": (
            "Encontrada via ScienceDirect/LeapSpace (busca assistida por IA "
            "do usuario, 2026-08) + confirmada parcialmente via busca "
            "direta (item 2). Complementa Ye 2025 (BI-RADS 4A) com um "
            "recorte BI-RADS 4 mais amplo e comparacao direta com "
            "radiologistas - relevante para o item 5/6 do enunciado "
            "(explicabilidade e comparacao com desempenho clinico)."
        ),
        "citacao_bibliografica_abnt": (
            "YANG, L.; ZHANG, N.; JIA, J.; MA, Z. Deep learning radiomics "
            "on grayscale ultrasound images assists in diagnosing benign "
            "and malignant of BI-RADS 4 lesions. Scientific Reports, 2024. "
            "DOI 10.1038/s41598-024-83347-x."
        ),
    },

    # =====================================================================
    # 3. REFERENCIAS BASE (DIRETRIZES CLINICAS / REVISOES)
    # =====================================================================

    "ACR_BIRADS_5ED_2013": {
        "id": "ACR_BIRADS_5ED_2013",
        "tipo": "Livro / Diretriz Clinica (American College of Radiology)",
        "titulo": (
            "ACR BI-RADS® Atlas: Breast Imaging Reporting and Data System"
        ),
        "autores": ["American College of Radiology — ACR"],
        "ano": 2013,
        "edicao": "5ª edição",
        "editora": "American College of Radiology",
        "isbn": "978-1-55903-863-8",
        "como_usar": (
            "Na secao Metodologia ao introduzir o lexicon BI-RADS e a "
            "harmonizacao 4a/4b/4c → categoria 4. Sempre que citar faixas de "
            "malignidade esperadas (BR2<2%, BR5≥95%)."
        ),
        "citacao_bibliografica_abnt": (
            "AMERICAN COLLEGE OF RADIOLOGY — ACR. ACR BI-RADS® Atlas: Breast "
            "Imaging Reporting and Data System. 5. ed. Reston: ACR, 2013. "
            "ISBN 978-1-55903-863-8."
        ),
    },

    "VIRMANI_REVIEW_CAD_2022": {
        "id": "VIRMANI_REVIEW_CAD_2022",
        "tipo": "Revisao Sistematica (Survey)",
        "titulo": (
            "A characterization approach for the review of CAD systems designed "
            "for breast tumor classification using B-mode ultrasound images"
        ),
        "autores": ["Jitendra Virmani", "Ritu Agarwal"],
        "ano": 2022,
        "veiculo": "Archives of Computational Methods in Engineering",
        "volume": 29,
        "numero": 3,
        "paginas": "1485-1523",
        "doi": "10.1007/s11831-021-09629-0",
        "como_usar": (
            "Na Introducao e Trabalhos Relacionados. Esta revisao descreve a "
            "linha do tempo de tecnicas de handcrafted → CNN para USG mama e "
            "lista 60+ trabalhos publicados ate 2022 (nosso trabalho cobre a "
            "janela POS-2022: 2024-2026)."
        ),
        "citacao_bibliografica_abnt": (
            "VIRMANI, J.; AGARWAL, R. A characterization approach for the "
            "review of CAD systems designed for breast tumor classification "
            "using B-mode ultrasound images. Archives of Computational "
            "Methods in Engineering, v. 29, n. 3, p. 1485-1523, 2022. "
            "DOI 10.1007/s11831-021-09629-0."
        ),
    },

    "VALLEZ_BUS_UCLM_DATASET_2025": {
        "id": "VALLEZ_BUS_UCLM_DATASET_2025",
        "tipo": "Artigo Dataset 3 (para comparacao tamanho)",
        "titulo": "BUS-UCLM: Breast ultrasound lesion segmentation dataset",
        "autores": ["Noelia Vallez", "Gloria Bueno", "Oscar Deniz"],
        "ano": 2025,
        "veiculo": "Scientific Data (Nature)",
        "volume": 12,
        "artigo": 242,
        "doi": "10.1038/s41597-025-04562-3",
        "pmid": "39934113",
        "como_usar": (
            "Na secao Tabela comparativa de datasets. Mostrar a diversidade "
            "de bancos publicos e que BUS-BRA (1875) é o MAIOR dentre os "
            "3 publicados em 2024-2025 para USG mama."
        ),
        "citacao_bibliografica_abnt": (
            "VALLEZ, N. et al. BUS-UCLM: Breast ultrasound lesion "
            "segmentation dataset. Scientific Data, v. 12, art. 242, "
            "11 fev. 2025. DOI 10.1038/s41597-025-04562-3."
        ),
    },
}


# =====================================================================
# 2. INDICE TEMATICO (facilita citacao por assunto no texto academico)
# =====================================================================
BUSCA_POR_TEMA = {

    "bancos_de_dados_oficiais_obrigatorios": [
        "BUS_BRA_DATASET_2024",
        "BREAST_LESIONS_USG_DATASET_2024",
    ],

    "bancos_de_dados_publicos_usg_mama_2024_2026": [
        "BUS_BRA_DATASET_2024",
        "BREAST_LESIONS_USG_DATASET_2024",
        "VALLEZ_BUS_UCLM_DATASET_2025",
    ],

    "classificacao_binaria_usg_mama": [
        "BIANCONI_BREAST_ENSEMBLE_2025",
        "WEN_DENSENET_VIT_2025",
        "KOSHY_HEDNET_ENSEMBLE_2026",
        "LI_VIT_MULTIMODAL_2025",
        "BRUNO_DUALSTAGE_2025",
    ],

    "pre_processamento_clahe_usg_mama": [
        "WEI_VIT_BIRADS_2024",
    ],

    "classificacao_birads_multinomial": [
        "WEI_VIT_BIRADS_2024",
        "BUS_BRA_DATASET_2024",
    ],

    "ensembles_cnn_e_fusion": [
        "BIANCONI_BREAST_ENSEMBLE_2025",
        "KOSHY_HEDNET_ENSEMBLE_2026",
        "YE_INTEGRATED_BIRADS4A_2025",
        "ZHOU_VIT_DISTILL_2024",
    ],

    "modelos_hibridos_cnn_transformer_mamba_usg_2024_2026": [
        "WEN_DENSENET_VIT_2025",
        "KOSHY_HEDNET_ENSEMBLE_2026",
        "WEI_VIT_BIRADS_2024",
        "ZHOU_VIT_DISTILL_2024",
    ],

    "diagnostico_assistido_vs_radiologistas": [
        "YANG_RADIOMICS_BIRADS4_2024",
    ],

    "modelos_multimodais_dados_clinicos_radiomicos": [
        "YE_INTEGRATED_BIRADS4A_2025",
        "LI_VIT_MULTIMODAL_2025",
    ],

    "revisoes_sistematicas_survey": [
        "VIRMANI_REVIEW_CAD_2022",
    ],

    "diretrizes_clinicas_birads": [
        "ACR_BIRADS_5ED_2013",
    ],
}


# =====================================================================
# 3. FUNCAO UTILITARIA (ajuda a montar a referencia de secoes do texto)
# =====================================================================
def imprimir_referencias_ordenadas_por_ano(ids=None):
    """
    Imprime uma lista pronta para colar no Word (.docx) final,
    ja em ordem alfabetica de primeiro sobrenome (estilo ABNT
    simplificado, para uso em rascunho).
    """
    import locale
    try:
        locale.setlocale(locale.LC_ALL, "pt_BR.UTF-8")
    except Exception:
        pass
    refs = REFERENCES if ids is None else {k: REFERENCES[k] for k in ids if k in REFERENCES}
    items = sorted(refs.items(), key=lambda kv: kv[1]["autores"][0].split()[-1])
    print("=" * 78)
    print("REFERENCIAS BIBLIOGRAFICAS (ABNT — ordem alfabetica por 1º autor)")
    print("=" * 78)
    for _id, r in items:
        print(f"\n[{_id}]\n{r['citacao_bibliografica_abnt']}")
    print("\nFIM. Total:", len(items), "referencias.")


def imprimir_tabela_datasets():
    """Retorna uma tabela Markdown pronta para .md / .docx.
    Compara BUS-BRA vs Breast-LesionsUSG vs BUS-UCLM (3 mais recentes)."""
    ids = ["BUS_BRA_DATASET_2024", "BREAST_LESIONS_USG_DATASET_2024",
           "VALLEZ_BUS_UCLM_DATASET_2025"]
    print("| Dataset (Ano) | Origem | Imagens validas (nossa selecao) | % Maligno reportado | Seg. BI-RADS? | Folds padronizados? |")
    print("|---|---|---|---|---|---|")
    for i in ids:
        r = REFERENCES[i]
        maligno = {"BUS_BRA_DATASET_2024": "342/1064 tumores (32%)",
                   "BREAST_LESIONS_USG_DATASET_2024": "98/252 (39%)",
                   "VALLEZ_BUS_UCLM_DATASET_2025": "90/264 (34%)"}[i]
        folds = {"BUS_BRA_DATASET_2024": "✅ 5-fold + 10-fold (oficiais)",
                 "BREAST_LESIONS_USG_DATASET_2024": "❌ não (definir manual)",
                 "VALLEZ_BUS_UCLM_DATASET_2025": "❌ não"}[i]
        nome = f"{r['id'].split('_DATASET')[0]} ({r['ano']})"
        origem = {"BUS_BRA_DATASET_2024": "INCA, Brasil (Zenodo)",
                  "BREAST_LESIONS_USG_DATASET_2024": "Polônia (TCIA)",
                  "VALLEZ_BUS_UCLM_DATASET_2025": "Espanha (Nature Sci Data)"}[i]
        print(f"| {nome} | {origem} | {r['n_casos_validos_nosso_trabalho'] if 'n_casos_validos_nosso_trabalho' in r else '264'} lesões | {maligno} | ✅ | {folds} |")


if __name__ == "__main__":
    print("=== Total de referencias cadastradas:", len(REFERENCES), "===")
    imprimir_referencias_ordenadas_por_ano()
    print("\n\n=== Tabela comparativa de datasets recentes ===")
    imprimir_tabela_datasets()
