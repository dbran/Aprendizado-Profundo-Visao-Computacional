# Versão modelo — 1.2 Trabalhos relacionados (com Quadro 1)

> 06/12/2026. Atende ao **item 2 do enunciado** ("Levantamento e organização de trabalhos similares da
> literatura") e ao **item 3 do CLAIM 2024** (como o estudo se apoia no que já existe). Fica **dentro da
> Introdução**, como decidido.
>
> Fontes: `documentation/Artigo_referencias_ok.docx` (a sua tabela de 17 referências),
> `artigo/levantamento_literatura.md` (busca de 23/11, com a conferência) e o PDF do Wang
> (`artigo/diagnostics-16-01537.pdf`; os números de Wang abaixo foram conferidos no texto).
>
> Organizado **por tema, não artigo por artigo**, como pedia a orientação do esqueleto. Cada parágrafo
> termina no que **falta** naquele tema; o último junta as faltas e vira a ponte para a 1.3 (Objetivos).

---

## 1.2 Trabalhos relacionados

**[§1 — Bancos públicos]**
A classificação de lesões mamárias em ultrassonografia por aprendizado profundo depende de bancos
públicos com padrão de referência confiável. O BUS-BRA (GÓMEZ-FLORES et al., 2024) reúne 1.875 imagens de
1.064 pacientes atendidas no Brasil, com diagnóstico confirmado por biópsia, categoria BI-RADS atribuída
pelo especialista, máscaras de segmentação e uma partição oficial em cinco folds por paciente. Os autores
publicaram linhas de base com ResNet18 (AUC 0,931 ± 0,025) e ResNet50 (0,920 ± 0,021). O
Breast-Lesions-USG (PAWŁOWSKA et al., 2024), coletado na Polônia, traz imagens com máscaras, dados
clínicos e o BI-RADS com as subcategorias 4a, 4b e 4c, mas não traz linha de base de classificação. Outros
bancos, como o BUS-UCLM (VALLEZ et al., 2025), ampliaram a oferta de dados. Essa disponibilidade torna
possível treinar em um banco e testar em outro, o que um único banco não permite.

**[§2 — Modelos e desempenho dentro do mesmo banco]**
A maior parte dos trabalhos usa redes convolucionais pré-treinadas na ImageNet, às vezes combinadas em
*ensembles* ou com dados clínicos. Wen et al. (2025) compararam quatro arquiteturas com a imagem inteira e
obtiveram a maior AUC com a DenseNet121 (0,93). Koshy et al. (2026) combinaram três redes com um
classificador de *boosting* e relataram AUC de 0,962 no BUS-UCLM. No próprio Breast-Lesions-USG, Bianconi et
al. (2025) combinaram atributos de textura calculados à mão com redes convolucionais e relataram acurácia
de 87,5% com validação cruzada em três folds. Em comum, esses resultados foram obtidos com treino e teste
no **mesmo banco**, e não mostram em que parte da imagem o modelo se apoia para decidir.

**[§3 — Teste em outro banco]**
Quando o modelo é testado em um banco diferente do de treino, o desempenho cai. Wang (2026) avaliou redes
convolucionais e *vision transformers* em quatro bancos públicos, entre eles o BUS-BRA e o
Breast-Lesions-USG, e a AUC média caiu de 0,801 no teste interno para 0,719 entre bancos. O recorte da
lesão (ROI) reduziu a queda: do BUS-BRA para o Breast-Lesions-USG, a rede convolucional teve AUC de cerca de
0,79 com o ROI e de 0,72 com a imagem inteira. O estudo, porém, tratou cada imagem do BUS-BRA como uma paciente
diferente, usou o Grad-CAM apenas de forma qualitativa e deixou a comparação com a avaliação BI-RADS do
especialista como trabalho futuro.

**[§4 — Atalhos e explicabilidade]**
Uma explicação para essa queda é o aprendizado por atalhos (*shortcut learning*): o modelo aprende um
sinal que acompanha o rótulo no banco de treino, mas não é a doença, e que deixa de funcionar em outro
lugar (GEIRHOS et al., 2020). Em radiografias de tórax, modelos reconheceram o hospital e o equipamento de
origem em vez da doença (ZECH et al., 2018; DEGRAVE; JANIZEK; LEE, 2021). Mapas de calor como o Grad-CAM
(SELVARAJU et al., 2017) mostram onde o modelo olha, mas não provam que aquela região *causou* a
decisão. Outra linha de trabalho força o modelo a prever primeiro os descritores do BI-RADS, como margem e
orientação, e só depois a malignidade (BUNNELL et al., 2024; ZHAO et al., 2026), o que aproxima o
raciocínio do modelo do raciocínio do radiologista.

**[§5 — Lacuna]**
Assim, sabe-se que o desempenho cai entre bancos e que o recorte da lesão ajuda, mas não se mediu
diretamente quanto da decisão vem da lesão e quanto vem do fundo da imagem ou do aparelho, nem se os erros
do modelo coincidem com as categorias em que o próprio especialista tem dúvida. Este trabalho procura
responder a essas perguntas com intervenções na imagem, avaliadas no BUS-BRA e em um banco externo, e com
a comparação direta com a categoria BI-RADS do especialista (Seção 1.3).

---

### Quadro 1 — Trabalhos relacionados, organizados pelo que cada um responde

| Trabalho | Banco(s) | Entrada | Testou em outro banco? | Explicabilidade / atalhos | Relação com este trabalho |
|---|---|---|---|---|---|
| Gómez-Flores et al. (2024) | BUS-BRA | ROI em 3 canais | Não | Não | Banco de treino; protocolo do 3f; linha de base |
| Pawłowska et al. (2024) | Breast-Lesions-USG | — (só descreve o banco) | — | — | Banco do teste externo |
| Bianconi et al. (2025) | Breast-Lesions-USG + 2 outros | Atributos de textura + CNN | Não | Não | Único resultado de classificação no nosso banco externo |
| Wen et al. (2025) | BUSI + coorte própria | Imagem inteira | Não | Grad-CAM | Imagem inteira com transferência de aprendizado |
| Koshy et al. (2026) | BUSI, BUS-UCLM, UDIAT | Imagem inteira, *ensemble* | Não | Grad-CAM, SHAP | Desempenho alto dentro do banco |
| Wang (2026) | BUSI, BUS-UCLM, BUS-BRA, Breast-Lesions-USG | Imagem inteira × ROI | **Sim** | Grad-CAM qualitativo | Mais próximo do nosso: mesma dupla de bancos |
| Geirhos et al. (2020) | — (conceitual) | — | — | Define atalho | Eixo teórico do trabalho |
| Bunnell et al. (2024); Zhao et al. (2026) | Vários | Descritores BI-RADS | Não | Por conceitos | Ligação entre modelo e BI-RADS |
| **Este trabalho** | BUS-BRA → Breast-Lesions-USG | Imagem inteira, máscara, ROI | **Sim** | Grad-CAM + **intervenções** (apagar lesão com controle, forma × textura, máscara) + aparelho | Mede o atalho, em vez de só mostrar o mapa |

---

## Por que assim

1. **Por tema, não por artigo.** "Fulano fez X. Beltrano fez Y." não mostra raciocínio. Por tema, cada
   parágrafo conta uma etapa da história: existem bancos → os modelos vão bem dentro do banco → caem fora
   dele → atalho é uma explicação → falta medir. É isso que o "organização" do item 2 pede.
2. **"Quadro", não "Tabela".** Na norma brasileira, quadro é a tabela de **texto** (sem resultado
   numérico próprio). Assim ele não muda a numeração das Tabelas 1 a 5 que já estão nos modelos.
3. **O Quadro 1 não repete a Tabela 5.** O quadro organiza **quem fez o quê**; a Tabela 5 (Discussão 4.2)
   compara **os números** deles com os nossos. Por isso o quadro quase não tem métricas.
4. **A lacuna é a do Wang, não "ninguém testou em outro banco".** Desde o Wang (2026), essa frase seria
   falsa. A lacuna agora é: medir a causa (intervenção), comparar com o especialista e agrupar por
   paciente. Isso é o que só nós fizemos.
5. **Wang em tom neutro.** "Tratou cada imagem como uma paciente diferente" é um fato do artigo dele
   (Tabela 2: 1.875 imagens e 1.875 identificadores), não uma crítica. Não escreva "erro" nem "falha".

## ⚠ Para conferir antes de usar

- **Referências que não estão na sua tabela de 17**, que eu acrescentei porque o §4 precisa delas.
  São artigos conhecidos, mas **confira o DOI de cada uma antes de citar** (regra do levantamento):
  - Zech J. R. et al. *PLOS Medicine*, 2018 — modelo de pneumonia que reconhecia o hospital.
  - DeGrave A. J.; Janizek J. D.; Lee S.-I. *Nature Machine Intelligence*, 2021 — atalhos na COVID-19.
  - Selvaraju R. R. et al. *ICCV*, 2017 — Grad-CAM.
  - Geirhos R. et al. *Nature Machine Intelligence*, 2020 — já está no esqueleto, mas não na tabela.
- **Bianconi (87,5%)**: o `TODO.md` registra dúvida entre 80,2% e 87,5% para o Breast-Lesions-USG.
  Confirme no PDF antes de deixar o número; se não der, tire o número e mantenha só a frase.
- **Koshy (AUC 0,962) e Wen (0,93)** vêm da sua tabela, não do PDF. Se não der tempo de abrir, mantenha
  só o nome e a ideia, sem o número.
- **Wang: 0,801 → 0,719** e "o ROI melhorou o teste externo" estão no resumo e na p. 15 do PDF
  (conferidos). Os valores **0,79 e 0,72** (BUS-BRA → Breast-Lesions-USG) foram **lidos na Figura 4**
  (p. 13), por isso o "cerca de".
- **Zhao et al. (2026, Latent-CURE) e Bunnell et al. (2024)** são *preprints* do arXiv: cite como
  preprint.
- **Não citar** as três referências marcadas com ❌ no `levantamento_literatura.md` (o preprint
  "Mask-Guided…", Ramollari/Algorithms e o PMID 42664994): não foram encontradas e podem ter sido
  inventadas pela ferramenta de busca.
- O §1 diz "imagens com máscaras, dados clínicos e BI-RADS 4a/4b/4c": isso foi conferido no Excel do
  Breast-Lesions-USG que usamos. Não pus o total de imagens do banco porque o número oficial (266 no Wang)
  não bate com o nosso arquivo (256 linhas); o número que vale para nós já está na 2.2.
- **A 1.3 (Objetivos) precisa casar com o §5.** Se os objetivos ainda falam "testar em outro banco"
  como novidade, ajuste.
