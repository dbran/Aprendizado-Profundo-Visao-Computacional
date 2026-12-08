# Versão modelo — Resumo (08/12/2026)

> Estrutura pedida no esqueleto (CLAIM 2024, item 2): Objetivo · Materiais e Métodos · Resultados ·
> Conclusão. Precisa citar: dados públicos e retrospectivos, imagens/pacientes, divisão por paciente,
> validação cruzada de 5 folds, teste externo, métricas principais com incerteza.
> Base: v2 colada pela Denise + Objetivo dela (com os dois ajustes). Números conferidos nas Seções 3.1–3.6.

**Objetivo.** Avaliar o desempenho de modelos de aprendizado profundo na classificação de lesões mamárias
benignas e malignas em imagens de ultrassonografia, com validação cruzada no BUS-BRA e teste externo no
Breast-Lesions-USG; comparar e combinar suas predições com o BI-RADS; e investigar, com alterações na lesão,
no tecido adjacente e na máscara, se os modelos se apoiam na lesão ou em atalhos.

**Materiais e Métodos.** Estudo retrospectivo com dois bancos públicos. Redes neurais convolucionais com
diferentes entradas, entre elas a imagem inteira (3a) e o recorte da lesão em três canais (3f), foram
avaliadas por validação cruzada em cinco folds divididos por paciente no BUS-BRA (1.875 imagens; 1.064
pacientes) e testadas sem reajuste no Breast-Lesions-USG (252 imagens; 252 pacientes). A combinação do 3f
com o BI-RADS foi feita por regressão logística. A AUC foi estimada com IC 95% por bootstrap. Mapas
Grad-CAM e alterações controladas nas imagens e nas máscaras investigaram o que sustenta as predições.

**Resultados.** O 3f teve AUC de 0,922 (IC 95% 0,904–0,939) na validação cruzada e de 0,867 (0,819–0,911)
no teste externo, acima do BI-RADS agrupado (0,813) e abaixo do BI-RADS com subcategorias 4a, 4b e 4c
(0,930). O 3a caiu de 0,772 para 0,668. A combinação do 3f com o BI-RADS alcançou 0,911 (0,872–0,945) no
teste externo. Apagar a lesão ou uma região de controle reduziu igualmente a AUC do 3a, cujas ativações
distinguiram o aparelho de aquisição (AUC 0,83). No BUS-BRA, o 3f manteve AUC de 0,908 só com a silhueta
e caiu para 0,783 quando a máscara foi trocada por uma elipse.

**Conclusão.** O modelo com recorte da lesão perdeu menos desempenho no teste externo e se apoiou na forma
dada pela máscara do especialista; o de imagem inteira não dependeu especificamente da lesão. Avaliar esses
modelos exige teste externo, comparação com o especialista e intervenções que verifiquem o uso da lesão.
