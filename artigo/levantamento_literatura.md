# Levantamento de literatura: ultrassom mamário + BI-RADS + BUS-BRA + shortcut learning

Busca feita pela Denise em 23/11/2026. Abaixo está o conteúdo original resumido, seguido da conferência
de cada referência e dos diferenciais do nosso trabalho.

> **Regra:** só citar no artigo as referências com status ✅. As marcadas com ❌ não foram
> encontradas e podem ter sido inventadas pela ferramenta de busca (alucinação).

## 1. Ideia central da busca

- Modelos profundos aprendem características reais da lesão, alinhadas ao léxico BI-RADS: margem,
  orientação, ecogenicidade, sombra acústica posterior e calcificações.
- Mas parte do desempenho interno vem de **atalhos**:
  - assinatura do aparelho: speckle, ganho, foco, transdutor, fabricante com prevalência diferente;
  - artefatos de tela: calipers, marcadores, caixas de Doppler, bordas da interface;
  - contexto fora da lesão e **vazamento por paciente** (divisão por imagem em vez de por paciente).
- Lacunas apontadas:
  1. quantificar no BUS-BRA quanto da acurácia vem da lesão e quanto vem do fundo ou do aparelho;
  2. usar o BI-RADS como variável de controle e ver se o modelo resolve os casos limítrofes (3 e 4).

## 2. Conferência das referências (busca na web em 23/11/2026)

| Referência citada na busca | Status | O que encontramos |
|---|---|---|
| *A Mask-Guided, Explainable Deep-Learning Framework with Verifiable Attention…* (preprint, out/2026) | ❌ não encontrado | Nada com esse título. O parecido mais próximo é o ProtoCAM (arXiv 2609.13340), que é mask-guided e few-shot, mas não confirmamos se usa o BUS-BRA. |
| Ramollari et al., *Breast Ultrasound Classification Under Cross-Dataset Shift…*, Algorithms (MDPI), nov/2026 | ❌ autor e revista não batem | O trabalho real mais próximo é **Wang L., "Breast Ultrasound AI Under Dataset Shift: A Patient-Leakage-Aware Benchmark", *Diagnostics* 2026;16(10):1537, doi:10.3390/diagnostics16101537**. Usa **BUSI, BUS-UCLM, BUS-BRA e BrEaST** (o nosso teste externo!). Nele, a AUROC média cai de 0,801 para 0,719 entre bancos. ⚠ Ler o texto completo. |
| Zhao et al., *Latent-CURE…*, MICCAI 2026 / arXiv 2606.29928 | ✅ existe no arXiv | Zhao W., Tan X., Gan L., Liu L., Qiu X. Faz o modelo inferir descritores BI-RADS (margem → calcificação → orientação) antes do diagnóstico. ⚠ Confirmar se foi aceito no MICCAI. |
| *Appearance-aware robustness probes for strict external breast ultrasound segmentation…* (PMID 42664994) | ❌ não encontrado | Nenhum resultado com esse título. Antes de citar, conferir o PMID diretamente no PubMed. |
| Gómez-Flores W. et al., *BUS-BRA…*, Med Phys 2024, doi:10.1002/mp.16812 | ✅ | Artigo original do banco: 1.875 imagens de 1.064 pacientes, com biópsia e BI-RADS 2–5. Já está nas nossas referências. |

Outros achados da conferência que podem servir:
- Bunnell et al., *Learning a Clinically-Relevant Concept Bottleneck for Lesion Detection in Breast
  Ultrasound*, arXiv 2407.00267. O modelo prevê descritores BI-RADS antes de dar a malignidade.
- *Interpretable Deep Transfer Learning for Breast Ultrasound Cancer Detection: A Multi-Dataset Study*,
  arXiv 2509.05004. Comenta que BUSI e BUS-BRA são bancos "limpos demais".

## 3. Cruzamento com o que já fizemos e nossos diferenciais

| Lacuna ou tema da literatura | O que já temos | Diferencial? |
|---|---|---|
| Máscara da lesão como canal extra para forçar o foco na lesão | 3f: ROI em 3 canais [ROI, ROI×máscara, máscara], protocolo Gómez-Flores | **Não é novidade.** É uma técnica conhecida e nós a usamos como *contraste*. |
| Treinar no BUS-BRA e testar em outro banco | Teste externo no BrEaST (Breast-Lesions-USG) | **Parcial.** Wang 2026 já faz BUS-BRA ↔ BrEaST. Precisamos citá-lo e mostrar o que acrescentamos. |
| Quantificar lesão × fundo no BUS-BRA (lacuna 1) | **Pista 2**: apagar a lesão × apagar uma região de controle de mesmo tamanho, com bootstrap pareado, **no BUS-BRA e no teste externo** | **Sim.** É uma *intervenção* (mexer na imagem e medir o efeito), não só um mapa de calor. Repetimos no teste externo. |
| Assinatura do aparelho | **Toshiba**: padronização indireta por BI-RADS separa a mistura de casos (≈1/3 do excesso de FP) do efeito do aparelho; o detetive linear reconhece o aparelho pelas 64 pistas do 3a (AUC 0,83; 0,84 só nos benignos); o FP continua alto sem a lesão | **Sim, e é o mais forte.** A literatura cita o aparelho como possível atalho. Nós medimos e separamos o *confundimento* (casos mais difíceis) do *atalho*. |
| BI-RADS como controle (lacuna 2) | Erro por BI-RADS nos dois bancos, com **4a/4b/4c** no BrEaST; BI-RADS como baseline em cada fold; 3g com fusão do BI-RADS | **Sim.** O modelo erra onde o especialista hesita (4b: 48%). O fold difícil é o mesmo para os modelos e para o BI-RADS, então a dificuldade está nos dados. |
| Modelo sem restrição × com restrição espacial | 3a (atalho: FP Toshiba 38% × GE 18%) × 3f (8% × 8%) | **Sim.** A mesma pergunta respondida nos dois lados: a restrição à lesão *elimina* a diferença entre aparelhos. |

**Frase-tese candidata:** "Mais do que propor um modelo, medimos *por que* ele acerta. Com intervenções
na imagem, padronização por BI-RADS e sondagem das representações internas, separamos o sinal da
lesão de dois atalhos (aparelho e contexto fora da lesão) e mostramos que restringir a entrada à lesão
remove o atalho do aparelho, no banco interno e no teste externo."

### Pontos fracos a assumir na seção de limitações
- Os atalhos aparecem com força no **3a**, que é o modelo fraco. Falta mostrar se o 3f, o melhor,
  passa no mesmo teste de intervenção.
- O n do Toshiba é pequeno (71 benignos): falar em "indício", não em "prova".
- Não sabemos se as imagens do BUS-BRA têm calipers ou marcadores. ⚠ Conferir uma amostra.
