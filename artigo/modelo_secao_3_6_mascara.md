# Versão modelo — 3.6 Dependência da máscara manual (Pista 4, com Figura 9)

> 06/12/2026. Fecha os Resultados. Métodos correspondentes: Seção 2.8, §9.
>
> Fontes (nada foi retreinado):
> - `resultados/experimento_mascara_3f_probs.npz` (gravado por `experimento_mascara_3f.py`, rodado por
>   você em 01/12; a versão "original" repete as previsões salvas, diferença máxima de 1,2 × 10⁻⁷);
> - `resultados/experimento_mascara_3f_ic_pareado.csv` (IC pareado; por paciente no BUS-BRA;
>   `scripts/ic_perturbacoes_mascara.py`);
> - Figura e AUC/sensibilidade agrupadas de cada versão: `scripts/figura9_mascara.py` (novo) →
>   `resultados/graficos/fig9_mascara_3f.png` (300 dpi, vírgula decimal).
>
> **Mudança em relação à auditoria de 01/12:** lá a tabela usava **média ± DP dos folds** (AUC 0,929 na
> original). Aqui uso a **AUC agrupada** (0,922) e as **diferenças pareadas com IC**, como nas Seções 3.1
> a 3.5. Os valores mudam um pouco (ex.: elipse 0,795 → 0,783; retângulo 0,725 → 0,707), mas a leitura é
> a mesma.

---

## 3.6 Dependência da máscara manual

**[§1 — BUS-BRA]**
No BUS-BRA, contornos mais folgados que o do especialista reduziram pouco a AUC do 3f: −0,009 (IC 95%
−0,015 a −0,002) com dilatação de 10% e −0,019 (−0,028 a −0,010) com dilatação de 20% (Figura 9B).
Contornos mais justos tiveram efeito maior, sobretudo na sensibilidade, que caiu 0,125 (−0,157 a −0,094)
com erosão de 10% e 0,260 (−0,302 a −0,222) com erosão de 20%, passando de 0,774 para 0,514 (Figura 9C).
Com uma elipse de mesma posição, área e orientação no lugar do contorno, a AUC caiu para 0,783 (diferença
de −0,139; −0,162 a −0,117) e a sensibilidade, para 0,031: a mediana da probabilidade de malignidade das
lesões malignas passou de 0,915 para 0,032, e 29,5% das decisões mudaram. Sem nenhum formato (retângulo do
recorte), a AUC caiu para 0,707 (−0,215; −0,245 a −0,186).

**[§2 — Teste externo]**
No Breast-Lesions-USG, nas erosões e dilatações, o IC 95% da diferença de AUC incluiu o zero (diferenças de
−0,015 a +0,002), mas as erosões reduziram a sensibilidade (−0,092; −0,163 a −0,022 com 10% e −0,153;
−0,243 a −0,072 com 20%), e as quatro alterações aumentaram a especificidade (de +0,071 a +0,169). A
elipse reduziu a AUC em 0,082 (−0,133 a −0,035) e levou a sensibilidade a 0,010, mudando 51,6% das
decisões. Com o retângulo, o IC 95% da diferença de AUC incluiu o zero (−0,032; −0,083 a +0,017), e a
sensibilidade foi de 0,908.

---

### Figura 9 — legenda sugerida

**Figura 9.** Dependência do 3f em relação à máscara desenhada pelo especialista. (A) Uma lesão maligna do
BUS-BRA (fold 1) com a máscara original e as seis alterações; a imagem é o primeiro canal da entrada do
3f, com o contorno da máscara em amarelo, e P é a probabilidade de malignidade dada pelo modelo do fold
em que a imagem estava no teste (em destaque, P < 0,5). (B) Mudança de AUC e (C) de sensibilidade, no
limiar de 0,5, em relação à máscara original, com IC 95% por *bootstrap* pareado (por paciente no
BUS-BRA). Azul = BUS-BRA (validação cruzada); laranja = Breast-Lesions-USG (teste externo, média dos cinco
modelos de fold). Os modelos não foram retreinados; o recorte e os três canais foram recalculados a partir
de cada máscara alterada.

Arquivo: `resultados/graficos/fig9_mascara_3f.png`

### Tabela para o apêndice (se quiser) — AUC agrupada e sensibilidade de cada versão

| Máscara | AUC BUS-BRA | Sens. BUS-BRA | AUC teste externo | Sens. teste externo |
|---|---|---|---|---|
| Original | 0,922 | 0,774 | 0,867 | 0,857 |
| 10% mais folgada | 0,913 | 0,766 | 0,869 | 0,837 |
| 20% mais folgada | 0,903 | 0,713 | 0,865 | 0,806 |
| 10% mais justa | 0,902 | 0,649 | 0,865 | 0,765 |
| 20% mais justa | 0,861 | 0,514 | 0,852 | 0,704 |
| Elipse | 0,783 | 0,031 | 0,785 | 0,010 |
| Retângulo | 0,707 | 0,626 | 0,835 | 0,908 |

Fonte: saída de `scripts/figura9_mascara.py`.

---

## Por que assim

1. **Seção própria, e não mais uma "pista" na 3.5.** As Pistas 1 a 3 perguntam se o modelo usa um
   atalho. Esta pergunta outra coisa: **o 3f funcionaria com a máscara de outra pessoa?** É a pergunta de
   uso clínico, e por isso conversa com a 4.4 (Implicações) e com as Limitações.
2. **A sensibilidade aparece junto com a AUC.** A elipse mostra por quê: a AUC cai "só" para 0,783, o que
   parece razoável, mas no limiar de 0,5 o modelo deixa de achar 97% dos cânceres. Sem o painel C, esse
   resultado ficaria escondido.
3. **Ordem dos painéis: do mais leve ao mais drástico.** Folgada → justa → elipse → retângulo. O leitor vê
   o efeito crescer à medida que a máscara perde a margem e depois o formato.
4. **Uma imagem de exemplo, com P em destaque quando vira "benigna".** Mostra em uma linha o que a tabela
   diz em muitas: a mesma lesão maligna vira benigna quando a margem irregular some.

## O que vai para a Discussão

- **4.3:** o 3f olha a lesão, mas decide em boa parte pelo **contorno desenhado**. Uma lesão maligna
  redesenhada como elipse lisa passa a ser lida como benigna. Isso combina com o BI-RADS (margem não
  circunscrita = suspeita) e com a Pista 3 (a forma sustenta a decisão no BUS-BRA).
- **4.3:** no teste externo, o modelo depende menos da máscara (o retângulo quase não muda a AUC). A
  hipótese da auditoria continua valendo, como **hipótese**: parte da força do formato no BUS-BRA pode vir
  do **estilo de desenho** das anotações daquele banco, que o modelo aprendeu junto com a anatomia.
- **4.4:** na prática, a máscara viria de outro profissional ou de um modelo de segmentação. Um contorno
  **mais justo** custa sensibilidade (cânceres perdidos), o que é o erro mais grave. O 3f, como está, só
  serve com uma segmentação cuidadosa da margem.
- **Achado novo, para pensar:** no teste externo, as **quatro erosões e dilatações** aumentaram a
  especificidade (+0,07 a +0,17; a elipse também, +0,31; só o retângulo a reduziu, −0,14). Como a especificidade do 3f no externo é o ponto fraco (0,688; Seção 3.2), isso sugere
  que parte dos falsos positivos externos está ligada a detalhes do contorno das máscaras do Breast. É só
  uma pista: não afirme sem mais análise.

## ⚠ Para conferir antes de usar

- **Elipses perfeitas e retângulos nunca apareceram no treino.** Parte da queda pode ser estranhamento do
  modelo (entrada fora da distribuição), e não só perda de informação. Uma frase nas Limitações (4.5).
- **Erosão e dilatação mudam também o recorte e a escala** (o recorte sai da máscara). O experimento mede
  o efeito da máscara inteira, que é o que mudaria com outro anotador, e não o do contorno isolado. Isso já
  está na 2.8, §9; não repita aqui.
- **Breast, elipse: sensibilidade 0,010** = 1 das 98 malignas. Confira se quer escrever "1 de 98" no texto,
  que é mais claro.
- **Calipers (achado lateral da auditoria):** a imagem de exemplo tem cruzes brancas de medida na borda da
  lesão. Se for citar, conte numa amostra antes; senão, deixe de fora.
- Na auditoria de 01/12, a tabela de Pista 4 usa média ± DP dos folds. **Não misture** as duas tabelas no
  artigo: use a deste arquivo.
