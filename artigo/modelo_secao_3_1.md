# 3.1 Desempenho dos modelos na validação cruzada — versão de 02/12/2026

> Escrita a partir do rascunho da Denise. Números conferidos em `relatorio_treinos_parte3.md`
> (tabela de métricas e McNemar), `resultados/ic_paciente.csv`, `resultados/diferencas_pareadas.csv` e
> `resultados/3f_historicos_10.pkl` (curvas de aprendizado). Referências de figuras e tabelas conforme
> `plano_figuras_tabelas.md`: Tabela 3, Figura 3 (variância entre folds), Figura 4 (curvas de aprendizado).

---

**3.1 Desempenho dos modelos na validação cruzada**

A Tabela 3 apresenta o desempenho dos sete modelos e da categoria BI-RADS no BUS-BRA. As AUCs médias
variaram de 0,706 ± 0,045 (3d) a 0,929 ± 0,030 (3f). Os modelos com rede pré-treinada e base congelada
(3c e 3d) tiveram AUCs inferiores às da rede simples treinada do zero (3a, 0,781 ± 0,032). O ajuste fino
com recorte da lesão (3e a 3g) elevou as AUCs para 0,907–0,929. O modelo 3b, que recebe apenas a máscara
da lesão, alcançou AUC de 0,793 ± 0,012, próxima à do 3a, que recebe a imagem inteira.

Os quatro modelos treinados sem balanceamento de classes (3a a 3d) apresentaram sensibilidade inferior à
especificidade; no caso extremo, o 3d teve especificidade de 0,934 ± 0,044 e sensibilidade de 0,207 ±
0,088. Com balanceamento, o 3f alcançou acurácia de 0,871 ± 0,033, sensibilidade de 0,774 ± 0,094 e
especificidade de 0,918 ± 0,034. A categoria BI-RADS atribuída pelo especialista, usada como escore, teve
AUC de 0,889 ± 0,026.

A Figura 3 mostra o resultado de cada fold. A variação entre folds foi maior na sensibilidade do que na
AUC, sobretudo nos modelos sem balanceamento (no 3c, de 0,26 a 0,64). Entre os modelos com ajuste fino, a
maior amplitude de AUC foi a do 3e (0,834 a 0,945), e a do 3f foi de 0,886 a 0,965. Nas curvas de
aprendizado do 3f (Figura 4), a perda de validação, na média dos folds, atingiu o mínimo na 6ª época
(0,341) e subiu levemente até a 20ª (0,367), enquanto a perda de treino continuou caindo (0,226); a
acurácia de validação permaneceu estável, entre 0,872 e 0,878, da 8ª à 20ª época.

Para as comparações pareadas, as previsões dos cinco folds foram reunidas em uma única curva (AUC
agrupada; 3f: 0,922, IC 95% 0,904 a 0,939). O 3f superou o BI-RADS em +0,033 (IC 95% +0,016 a +0,051) e
o 3e em +0,019 (+0,004 a +0,035), sem diferença em relação ao 3g (−0,001; −0,005 a +0,004). No limiar de
0,5, o teste de McNemar não identificou diferença entre os modelos 3e, 3f e 3g (p ajustado ≥ 0,485).

---

## Notas

- **O parágrafo das curvas descreve, não interpreta.** A leitura (início de sobreajuste depois da 6ª
  época, sem prejuízo da acurácia, porque não houve parada antecipada) vai para a Discussão e para as
  Limitações. O mínimo da perda de validação varia muito entre folds (épocas 3, 4, 6, 12 e 16).
- **⚠ Conferir na Figura 3** os valores lidos do gráfico: amplitude da sensibilidade do 3c (0,26 a 0,64)
  e da AUC do 3e (0,834 a 0,945). As AUCs por fold do 3f (0,886 a 0,965) estão conferidas na auditoria.
