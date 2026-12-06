# Plano de figuras e tabelas do artigo

> 02/12/2026. Cruzamento entre o que a professora pediu (enunciado, itens 3 a 7, e as anotações da
> apresentação), os gráficos que já existem em `resultados/graficos/` e o que falta fazer.
> ★ = já existe e serve · ✎ = existe, mas precisa de ajuste · ✚ = novo (sem retreinar nada).

## O que a professora pediu, item por item

| Pedido | Onde aparece no artigo |
|---|---|
| Item 3: validação cruzada, **curvas de aprendizado**, **médias e variâncias** | Tabela 3, Figura 3 (variância), Figura 4 (curvas) |
| Item 4: **comparar com a literatura** | Tabela 5 (Gómez-Flores e outros) — **obrigatória, ainda não planejada no texto** |
| Item 5: **IA explicável** | Figura 8 (Grad-CAM + pistas) |
| Item 6: patologia, **BI-RADS 4**, **tamanho** da lesão | Figura 6 (dispersão + erro por BI-RADS) + Figura 7 (subgrupos) |
| Item 7: teste no **Breast-Lesions-USG** | Tabela 4, Figuras 5 e 6 |
| Anotação 1: **variância entre os folds** | Figura 3 |
| Anotação 2: **Toshiba e falsos positivos** | Figura 8 (painel do aparelho) |
| Anotação 3: **Pista 2 nos dados de teste** (apagar a lesão no 3a, repetido no Breast em 22/11) | Figura 8 (painel da Pista 2) |
| Anotação 4: **erro por BI-RADS** | Figura 6 |

## Figuras, na ordem do artigo

| # | Figura | Seção | Situação | Fonte |
|---|---|---|---|---|
| 1 | Fluxograma dos dados (folds por paciente, teste externo intocado) | 2.5 | ✚ | — |
| 2 | **Exemplos de entrada** de cada modelo: imagem inteira (3a), máscara (3b), ROI 1 canal (3e), 3 canais (3f) | 2.4/2.6 | ★ feita 06/12 | `fig2_entradas_modelos.png` |
| 3 | Variância entre folds: AUC e sensibilidade, um ponto por fold | 3.1 | ★ | `fig3_variancia_folds.png` |
| 4 | Curvas de aprendizado (loss e acurácia, treino × validação) do 3f; as dos outros modelos no apêndice | 3.1 | ★ refeita 06/12 | `fig4_curvas_3f.png` (outros modelos: `historico_*.png`, apêndice) |
| 5 | ROC: validação cruzada × teste externo, **com o stacking e o ponto do especialista (BI-RADS)** | 3.2/3.3 | ✎ | painel central do resumo do 3f |
| 6 | **Análise de erros (decisão da Denise, 02/12): dispersão das probabilidades do 3f, BUS-BRA × Breast, com os pontos coloridos por BI-RADS**, ao lado do erro por BI-RADS em barras. A dispersão mostra *quais* casos erram e com que convicção; as barras quantificam | 3.4 | ✎ hoje só BUS-BRA, sem BI-RADS | `dispersao_probabilidades_3f.png`, `erro_por_birads.png` |
| 7 | Painel de subgrupos: histologia, tamanho, aparelho | 3.4 ou apêndice | ★ | `item6_desempenho_por_grupo.png` |
| 8 | Painel dos atalhos: Grad-CAM, apagar a lesão (com controle), forma × textura, aparelho | 3.5 | ✎ juntar | `gradcam_3a_3f.png`, `apagar_lesao_breast_vs_busbra.png`, `forma_textura_3f_busbra_vs_breast.png`, `analise_toshiba.png` |
| 9 | **Máscara: exemplo das 7 versões + dispersão original × elipse + Δ sensibilidade com IC** | 3.6 | ✎ / ✚ | `mascara_3f_exemplo.png`, `experimento_mascara_3f_probs.npz`, `_ic_pareado.csv` |

## Tabelas

| # | Tabela | Seção | Situação |
|---|---|---|---|
| 1 | Características dos bancos | 2.2 | ★ pronta |
| 2 | Modelos treinados | 2.6 | ★ pronta |
| 3 | Desempenho na validação cruzada (média ± DP + AUC agrupada com IC) | 3.1 | ★ pronta (auditoria, seção 2) |
| 4 | Teste externo: 3f, 3g, BI-RADS agrupado e com 4a/4b/4c, stacking | 3.2/3.3 | ★ números prontos |
| 5 | **Comparação com a literatura** | 3.1 ou 4 | ✎ base no `relatorio_treinos_parte3.md` |
| 6 | IC pareado das perturbações da máscara | 3.6 ou apêndice | ★ pronta |

## Padrão visual (passe único no fim)

Hoje os gráficos foram feitos em momentos diferentes e não conversam entre si:
- **decimal com ponto** em vários (ROC: "AUC = 0.867"); no artigo em português, **vírgula** em todos;
- **cores dos modelos mudam** de um gráfico para outro (o 3f é cinza na dispersão e azul no erro por
  BI-RADS); definir uma cor fixa por modelo e por banco;
- **títulos que interpretam** ("o modelo erra onde a nota do especialista é incerta") saem do gráfico e
  vão para a legenda da figura;
- eixos que não começam em zero só quando a legenda disser;
- mesma fonte e tamanho em todos; exportar em 300 dpi.

## Prioridade, se houver limite de figuras

Indispensáveis: 3, 5, 6, 9 e a Tabela 5 (pedidos da professora + o achado central).
Depois: 8 e 4. Podem ir para o apêndice: 1, 2 e 7 (subgrupos).
