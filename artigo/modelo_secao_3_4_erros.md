# Versão modelo — 3.4 Análise de erros por categoria BI-RADS (com Figura 6)

> 06/12/2026. Atende à **anotação 4 da professora** (percentual de erro em cada BI-RADS) e ao item 6
> do enunciado (BI-RADS 4). Números gerados por `scripts/figura6_erro_birads.py` (novo; não retreina
> nada), que confere cada percentual com `resultados/erro_por_birads.csv` e para se algum não bater.
> Figura: `resultados/graficos/fig6_erro_por_birads_3f.png` (300 dpi, vírgula decimal).
>
> **Todos os números são do conjunto de teste**: no BUS-BRA, cada imagem foi prevista pelo modelo do
> fold em que ela estava no teste; no Breast, pela média dos cinco modelos de fold. Limiar de 0,5.

---

## 3.4 Análise de erros por categoria BI-RADS e subgrupos

*(Versão enxuta de 06/12: o texto dá o achado e o número principal; os detalhes estão nas Figuras 6 e 7
e na tabela do apêndice.)*

Na validação cruzada do BUS-BRA, o 3f cometeu 241 erros no limiar de 0,5 (104 falsos positivos e 137
falsos negativos), e o percentual de erro acompanhou a incerteza da categoria BI-RADS, de 3,9% no BI-RADS 2
a 23,4% no BI-RADS 4 (Figura 6A). A categoria 4 reuniu 37% das imagens, mas 67% dos erros. Nas categorias
de baixa suspeita, o 3f deixou de identificar 37 das 41 lesões malignas BI-RADS 2 ou 3 (90,2%), em geral
com probabilidade baixa.

No teste externo, o erro foi máximo no BI-RADS 4b (47,8% das 46 lesões; Figura 6B). Nas lesões BI-RADS 2
e 3, todas benignas, os falsos positivos subiram de 3,2% no BUS-BRA para 16,4%. Parte dos erros ocorreu
com alta convicção (probabilidade abaixo de 0,1 ou acima de 0,9): 39% no BUS-BRA e 32% no teste externo.
O 3g teve um padrão de erros semelhante ao do 3f.

Entre as malignas do BUS-BRA, a sensibilidade do 3f foi de 80,0% nos carcinomas ductais invasivos e de
37,8% nos tipos menos frequentes agrupados, e aumentou com o tamanho relativo da lesão, de 44,1% no
quartil das menores para 89,5% no das maiores (Figura 7). A comparação entre aparelhos está na Seção 3.5.

---

### Figura 6 — legenda sugerida

**Figura 6.** Probabilidade de malignidade atribuída pelo 3f a cada lesão, por categoria BI-RADS do
especialista, na validação cruzada do BUS-BRA (A; cada imagem prevista pelo modelo do fold em que estava
no teste) e no teste externo Breast-Lesions-USG (B; média dos cinco modelos de fold). Em cada categoria,
as lesões benignas (B) estão à esquerda e as malignas (M), à direita; a linha tracejada marca o limiar de
0,5. Pontos em destaque são erros: lesão benigna acima da linha (falso positivo) ou maligna abaixo dela
(falso negativo). No topo, percentual de erro do 3f em cada categoria, com IC 95% de Wilson (no painel A, o IC trata
as duas imagens de uma mesma paciente como independentes e é, por isso, um pouco estreito). Abaixo de
cada categoria, número de lesões benignas e malignas.

Arquivo: `resultados/graficos/fig6_erro_por_birads_3f.png`

### Figura 7 — legenda sugerida

**Figura 7.** Desempenho do 3f por subgrupo na validação cruzada do BUS-BRA: sensibilidade por tipo
histológico maligno (A), especificidade por tipo histológico benigno (B) e sensibilidade (C) e
especificidade (D) por quartil de tamanho relativo da lesão (área do retângulo da lesão dividida pela área
da imagem). Pontos: proporção; traços: IC 95% de Wilson, que trata as duas imagens de uma mesma paciente
como independentes. Em cinza, o 3a, como comparação. Abaixo de cada grupo, o número de lesões que entram
na proporção e, em C e D, a proporção de malignas do quartil.

Arquivo: `resultados/graficos/fig7_subgrupos_3f.png` (gerado por `scripts/figura7_subgrupos.py`, que
recalcula cada proporção e confere com `resultados/item6_desempenho_por_grupo.csv`).

### Tabela sugerida (apêndice, ou Tabela 6 se couber) — erro por BI-RADS dos três modelos

| Banco | BI-RADS | n (B/M) | 3a | 3f | 3g |
|---|---|---|---|---|---|
| BUS-BRA | 2 | 552/10 | 14,9% | 3,9% | 3,9% |
| BUS-BRA | 3 | 432/31 | 21,6% | 9,9% | 9,1% |
| BUS-BRA | 4 | 280/413 | 37,5% | 23,4% | 22,9% |
| BUS-BRA | 5 | 4/153 | 32,5% | 7,0% | 7,6% |
| Breast | 2 | 30/0 | 10,0% | 13,3% | 16,7% |
| Breast | 3 | 37/0 | 18,9% | 18,9% | 13,5% |
| Breast | 4a | 43/1 | 18,2% | 27,3% | 25,0% |
| Breast | 4b | 30/16 | 39,1% | 47,8% | 47,8% |
| Breast | 4c | 8/41 | 73,5% | 22,4% | 22,4% |
| Breast | 5 | 6/40 | 30,4% | 13,0% | 15,2% |

Limiar de 0,5. Fonte: `resultados/erro_por_birads.csv` (tem também IC, falso positivo e falso negativo
de cada célula).

---

## Por que assim

1. **O BI-RADS no eixo, não na cor.** Você tinha decidido "pontos coloridos por BI-RADS". Ao montar, seis
   cores para seis categorias ficaram difíceis de separar, também para quem tem daltonismo. Pondo cada
   categoria na sua coluna, a cor fica livre para mostrar o que interessa: **o erro**. A ideia (ver os dois
   bancos lado a lado, por BI-RADS, e com que convicção o modelo erra) continua a mesma.
2. **Uma figura em vez de duas.** A dispersão antiga e as barras de erro viraram um painel só: o
   percentual no topo de cada coluna faz o papel das barras. As barras dos três modelos vão para a tabela
   do apêndice.
3. **§1 e §2 separam os bancos** porque o Breast tem 4a/4b/4c e o BUS-BRA não; misturar confundiria.
4. **"37% das imagens, 67% dos erros"** é a frase que resume a anotação 4 em uma linha. Confira a conta:
   693/1.875 = 37,0%; 162/241 = 67,2%.

## O que vai para a Discussão (não escrever aqui)

- O modelo erra **onde o especialista também está em dúvida** (BI-RADS 4, e no Breast o 4b). Isso sugere
  que ele aprendeu algo parecido com os critérios do BI-RADS, e é coerente com a Pista 3 (forma).
- As malignas BI-RADS 2–3 que o 3f perde **com convicção** são lesões que *parecem* benignas também para
  o radiologista: provavelmente a imagem sozinha não tem a informação. É um limite do problema, não só do
  modelo.
- O aumento de falsos positivos nas lesões BI-RADS 2–3 do Breast (3,2% → 16,4%) mostra que a queda de
  especificidade no teste externo (Seção 3.2) **não** vem só das lesões difíceis: até lesões claramente
  benignas passaram a ser chamadas de malignas. Isso combina com mudança de aparelho/aquisição (Seção 3.5).
- Benignas 4c/5: o 3f "concorda" com o radiologista (10 de 14 chamadas de malignas). Não é necessariamente
  um defeito: são lesões que parecem malignas.

## ⚠ Para conferir antes de usar

- **IC de Wilson no BUS-BRA conta imagens**, e 76% das pacientes têm duas vistas: os IC do painel A ficam
  um pouco estreitos demais. Diga isso na legenda ou na 2.8 (uma frase basta).
- **Breast BI-RADS 4a tem 1 maligna só**, e o 2 e o 3 não têm nenhuma: ali o "erro" é só falso positivo.
  Não compare falso negativo entre categorias com n tão pequeno.
- **Viés de verificação** (o mesmo da 3.3): no Breast, as lesões BI-RADS 2–3 foram confirmadas em geral
  por acompanhamento, não por biópsia. O rótulo "benigna" delas é um pouco menos certo.
- A frase do 3g ("diferença máxima de 5,4 p.p.") foi tirada da tabela: Breast BI-RADS 3, 18,9% × 13,5%.
- A Figura 6 substitui `dispersao_probabilidades_3f.png` e `erro_por_birads.png` no artigo. As duas antigas
  podem ficar nos slides.
- **§4 (acrescentado na revisão final de 06/12)**, números de `resultados/item6_desempenho_por_grupo.csv`
  (IC de Wilson, contando imagens). **Tamanho e prevalência andam juntos:** a proporção de malignas sobe
  de 7% no Q1 para 57% no Q4, então "sensibilidade maior nas lesões grandes" pode ser em parte efeito da
  mistura de casos. Diga isso na Discussão se usar.
- **Figura 7 refeita em 06/12** (`fig7_subgrupos_3f.png`): vírgula decimal, 3f em azul e 3a em cinza,
  n e IC de Wilson. Fica **no corpo**; a numeração das Figuras 8 e 9 não muda. A antiga
  `item6_desempenho_por_grupo.png` pode ficar só nos slides.
