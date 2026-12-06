# Versão modelo — 3.2 Teste externo e 3.3 Imagem e BI-RADS (com Tabela 4 e Figura 5)

> 05/12/2026. Números gerados por `scripts/tabela4_figura5.py` (novo; não retreina nada) e conferidos
> com `resultados/ic_paciente.csv`, `diferencas_pareadas.csv`, `stacking_auditoria.csv` e
> `experimento_apagar_lesao_breast.csv`. O script tem `assert` que para se algum AUC não bater com os
> arquivos já publicados.
> Saídas: `resultados/tabela4_teste_externo.csv`, `resultados/ponto_especialista_birads.csv`,
> `resultados/graficos/fig5_roc_cv_vs_externo.png` (300 dpi, vírgula decimal).
>
> Regra que segue valendo: **Resultados descrevem; a interpretação vai para a Discussão.** As frases
> que já interpretam estão marcadas com → nas notas, para você decidir se ficam aqui ou sobem para a 4.

---

## 3.2 Desempenho no teste externo

**[§1 — A queda]**
No Breast-Lesions-USG, todos os modelos tiveram AUC menor que na validação cruzada (Tabela 4). O 3f
passou de 0,922 para 0,867 (IC 95% 0,819 a 0,911), uma queda de 0,055, e o 3g, de 0,923 para 0,862
(0,816 a 0,906); a diferença entre os dois no teste externo teve IC 95% que incluiu o zero (+0,005; −0,005 a
+0,015). O 3a, que recebe a imagem inteira, teve a maior queda: de 0,772 para 0,668 (0,594 a 0,734). A
categoria BI-RADS do especialista, usada como escore com as mesmas quatro categorias do BUS-BRA (2, 3, 4
e 5), também caiu, de 0,889 para 0,813 (0,773 a 0,852).

**[§2 — O ponto de operação muda]**
No limiar fixo de 0,5, o equilíbrio entre sensibilidade e especificidade do 3f se inverteu entre os
bancos (Figura 5, quadrados). Na validação cruzada, a sensibilidade foi de 0,774 e a especificidade, de
0,918; no teste externo, a sensibilidade subiu para 0,857 (0,785 a 0,924) e a especificidade caiu para
0,688 (0,615 a 0,760). O 3a, no mesmo limiar, identificou apenas 39,8% das lesões malignas do teste
externo (sensibilidade 0,398; 0,303 a 0,495), com especificidade de 0,825.

---

## 3.3 Comparação com a categoria BI-RADS e combinação com o 3f

**[§1 — 3f × especialista]**
No teste externo, o 3f superou o BI-RADS agrupado em 2/3/4/5 (diferença de AUC +0,054; IC 95% +0,003 a
+0,105), mas ficou abaixo do BI-RADS com as subcategorias 4a, 4b e 4c, que alcançou AUC de 0,930 (0,897 a
0,957; diferença −0,063; −0,106 a −0,019). Ao considerar BI-RADS ≥ 4 como resultado positivo, que é o corte em que o laudo recomenda biópsia, obtiveram-se sensibilidade de 0,932 (IC 95% 0,910 a 0,950) e
especificidade de 0,776 (0,752 a 0,798) no BUS-BRA, e sensibilidade de 1,000 (0,962 a 1,000) e
especificidade de 0,435 (0,359 a 0,514) no teste externo (Figura 5, círculos). No teste externo, o 3f no
limiar de 0,5 classificou como benignas 106 das 154 lesões benignas, contra 67 do corte BI-RADS ≥ 4, e deixou de identificar 14 das 98 lesões malignas, contra nenhuma com esse corte.

**[§2 — Stacking]**
A combinação do 3f com o BI-RADS por regressão logística (*stacking*), que é uma análise exploratória
(Seção 2.7), teve AUC de 0,941 (0,926 a 0,956) na validação cruzada, superior à do 3f em +0,019 (+0,012
a +0,028). Aplicada ao teste externo sem nenhum ajuste, alcançou 0,911 (0,872 a 0,945), superior à do 3f
em +0,044 (+0,023 a +0,069) e, em relação ao BI-RADS com subcategorias, com IC 95% da diferença que incluiu o zero (−0,018;
−0,046 a +0,008). Entre as abordagens com AUC disponível nos dois bancos, foi a de menor queda (−0,030).

---

### Tabela 4 — Desempenho na validação cruzada (BUS-BRA) e no teste externo (Breast-Lesions-USG)

| Modelo | AUC BUS-BRA (agrupada) | AUC teste externo (IC 95%) | Diferença | Sensibilidade* (IC 95%) | Especificidade* (IC 95%) |
|---|---|---|---|---|---|
| 3a — imagem inteira | 0,772 | 0,668 (0,594–0,734) | −0,104 | 0,398 (0,303–0,495) | 0,825 (0,761–0,884) |
| 3f — ROI em 3 canais | 0,922 | 0,867 (0,819–0,911) | −0,055 | 0,857 (0,785–0,924) | 0,688 (0,615–0,760) |
| 3g — 3f + BI-RADS na rede | 0,923 | 0,862 (0,816–0,906) | −0,061 | 0,847 (0,767–0,914) | 0,701 (0,628–0,772) |
| BI-RADS, categorias 2/3/4/5 | 0,889 | 0,813 (0,773–0,852) | −0,076 | — | — |
| BI-RADS com 4a/4b/4c | — | 0,930 (0,897–0,957) | — | — | — |
| BI-RADS ≥ 4 (decisão de biópsia)† | — | — | — | 1,000 (0,962–1,000) | 0,435 (0,359–0,514) |
| 3f + BI-RADS (*stacking*)‡ | 0,941 | 0,911 (0,872–0,945) | −0,030 | 0,929 (0,874–0,978) | 0,649 (0,571–0,724) |

\* No teste externo, limiar de 0,5. † Proporções com IC de Wilson; no BUS-BRA, sensibilidade 0,932 e
especificidade 0,776. ‡ Análise exploratória, proposta depois do resultado do 3g. IC 95% por *bootstrap*
(2.000 reamostragens); no teste externo, cada lesão recebeu a média das probabilidades dos cinco modelos
de fold. AUC do BUS-BRA: previsões fora do fold reunidas em uma única curva (Seção 2.8).

### Figura 5 — legenda sugerida

**Figura 5.** Curvas ROC na validação cruzada do BUS-BRA (A) e no teste externo Breast-Lesions-USG (B).
As linhas pontilhadas laranja tratam a categoria BI-RADS do especialista como escore; em B, a linha
laranja contínua e fina usa as subcategorias 4a, 4b e 4c. Os círculos marcam a decisão clínica de
biópsia (BI-RADS ≥ 4) e os quadrados, o 3f no limiar de 0,5. Em B, os modelos são a média dos cinco
modelos de fold treinados no BUS-BRA, sem nenhum ajuste ao banco externo.

Arquivo: `resultados/graficos/fig5_roc_cv_vs_externo.png`

---

## Por que assim

1. **A 3.2 só mostra a queda; a 3.3 compara com o especialista.** Separar as duas deixa cada parágrafo
   com uma única mensagem e casa com os objetivos 2 e 3 da Introdução.
2. **O BI-RADS também cai, e isso vai no texto.** É o dado mais útil para a Discussão: se o escore do
   especialista também perde 0,076, parte da queda dos modelos vem de o banco externo ser **mais difícil**
   (55% das lesões são BI-RADS 4, contra 37% no BUS-BRA), e não só de o modelo não generalizar. Aqui
   ele aparece como fato; a leitura fica para a 4.1.
3. **Sempre com IC, e diferença pareada quando se compara.** "O 3f superou o BI-RADS" só é escrito
   porque o IC da diferença não cruza zero (+0,003 a +0,105), e mesmo assim no limite.
4. **Ponto de operação além da AUC.** A professora e o leitor clínico pensam em "quantas biópsias e
   quantos cânceres perdidos". O círculo do BI-RADS ≥ 4 traduz a AUC nessa língua.

## ⚠ Para conferir antes de usar

- **Viés de verificação no Breast (importante para a Discussão e as Limitações).** No Breast, **todas**
  as lesões BI-RADS 4 e 5 foram confirmadas por biópsia, e 55 das 67 lesões BI-RADS 2 e 3 só por
  acompanhamento (BI-RADS 2: 30 de 30; BI-RADS 3: 25 de 37). Ou seja, o próprio BI-RADS decidiu quem ia
  para a biópsia. Isso favorece o BI-RADS na comparação: a sensibilidade de 1,000 e a AUC de 0,930 das
  subcategorias provavelmente estão **otimistas**. É o motivo mais forte para **não** escrever "o
  especialista é melhor que o modelo" sem ressalva.
- **IC de Wilson do BI-RADS ≥ 4 no BUS-BRA** trata as 1.875 imagens como independentes (duas vistas por
  paciente), então é um pouco estreito demais. Como está só na nota da tabela, basta dizer isso na nota,
  ou trocar por *bootstrap* por paciente, se quiser.
- **IC na terceira casa.** O script novo sorteia na mesma semente, mas em outra ordem, e por isso alguns IC
  diferem na terceira casa (3f: 0,819–0,910 no script, 0,819–0,911 no `ic_paciente.csv`). A tabela acima
  usa os valores do `ic_paciente.csv`, que já estão na auditoria, para o artigo ter um número só.
- → A frase "Entre todas as abordagens, foi a de menor queda entre os bancos" já é meio interpretação.
  Pode ficar, porque é um número da tabela, mas não acrescente o "porquê" aqui.
- Os nomes "3a", "3f", "3g" só funcionam se a 2.6 (Tabela 2) os tiver apresentado. No Word, confira se a
  Tabela 2 vem antes.
