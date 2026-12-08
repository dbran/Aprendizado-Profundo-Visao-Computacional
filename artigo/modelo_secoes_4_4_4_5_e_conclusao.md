# Versão modelo — 4.4 Implicações, 4.5 Limitações e 5 Conclusão

> 06/12/2026. Fecha a Discussão. CLAIM 2024: itens 39 (limitações, incluindo viés e generalização) e
> 40 (implicações para a prática). Números vindos de `resultados/tabela4_teste_externo.csv`,
> `ponto_especialista_birads.csv` e das seções 3.1 a 3.6. As contagens de biópsias (VP, VN, FP, FN) são
> as proporções da Tabela 4 multiplicadas pelo número de lesões (98 malignas e 154 benignas no teste
> externo).
>
> Texto da seleção sequencial adaptado do que já estava pronto na `auditoria_ic_stacking_limitacoes.md`.

---

## 4.4 Implicações para uso clínico

**[§1 — Em números de biópsias]**
Traduzido em decisões, num cenário hipotético de encaminhamento (o estudo é retrospectivo), o resultado do
teste externo mostra o tamanho do desafio. Das 154 lesões benignas
do Breast-Lesions-USG, o corte BI-RADS ≥ 4 mandaria 87 para biópsia, sem deixar passar nenhum câncer. O
3f, no limiar de 0,5, mandaria 48, mas deixaria passar 14 das 98 lesões malignas; o *stacking* mandaria 54 benignas (entre 145 lesões
encaminhadas) e deixaria passar 7. Nenhum dos modelos, portanto, poderia substituir o critério do especialista para
dispensar biópsias: em mama, deixar passar um câncer pesa muito mais do que uma biópsia benigna a mais.

**[§2 — Onde um modelo poderia ajudar]**
O uso mais plausível é como segunda opinião nas lesões BI-RADS 4, em que o especialista recomenda biópsia,
mas a maioria das lesões é benigna (no teste externo, 81 de 139). Para esse papel, três condições seriam
necessárias. Primeiro, um limiar escolhido para sensibilidade próxima de 100% e recalibrado em cada
serviço, porque o ponto de operação mudou entre os bancos (Seção 3.2). Segundo, uma segmentação da lesão
confiável, já que o 3f depende do contorno e perde sensibilidade com contornos mais justos (Seção 3.6).
Terceiro, uma validação prospectiva, com pacientes consecutivas e todas as lesões verificadas pelo mesmo
critério. Os modelos que recebem o BI-RADS (3g e *stacking*) não são independentes do especialista: eles
combinam a opinião dele com a imagem.

**[§3 — Para quem desenvolve modelos]**
Os resultados também indicam cuidados de desenvolvimento: dividir os dados por paciente, testar em um
banco externo intocado e, antes de confiar em um mapa de calor, verificar com intervenções na imagem se o
modelo usa a lesão. Um modelo de imagem inteira com AUC de 0,77 no próprio banco pode estar apoiado em
parte no aparelho, e isso só apareceu quando a lesão foi apagada e comparada com um controle.

---

## 4.5 Limitações

**[§1 — Padrão de referência e viés de verificação]**
No Breast-Lesions-USG, todas as lesões BI-RADS 4 e 5 foram confirmadas por biópsia, enquanto a maioria das
BI-RADS 2 e 3 foi confirmada apenas por acompanhamento (55 de 67). Como o próprio BI-RADS decidiu quem
seria biopsiado, a comparação pode favorecer o especialista: a sensibilidade de 100% e a AUC de 0,930 do BI-RADS com
subcategorias podem estar superestimadas, em magnitude que os dados não permitem quantificar, e o rótulo "benigno" das lesões acompanhadas é menos
certo que o das biopsiadas.

**[§2 — Seleção sequencial dos modelos]**
Os sete modelos foram desenvolvidos em sequência, e cada versão foi desenhada depois de conhecidos os
resultados da anterior nos mesmos folds de teste. A escolha do 3f como modelo principal usou, portanto, os
próprios dados de avaliação, e sua AUC na validação cruzada pode estar levemente otimista. O teste externo
não sofre desse problema, porque nenhuma decisão passou por ele. A análise de *stacking* foi proposta depois do resultado do 3g, sem validação cruzada aninhada, e é
exploratória, embora seu ganho se mantenha no teste externo. Um
conjunto de teste reservado desde o início, ou uma validação cruzada aninhada, evitaria a questão.

**[§3 — Treinamento]**
Os modelos foram treinados por um número fixo de épocas, sem parada antecipada, e o modelo final foi o da
última época. Nas curvas do 3f, a perda de validação atingiu o mínimo na 6ª época e subiu levemente depois,
o que indica início de sobreajuste, embora a acurácia de validação tenha se mantido estável. Cada modelo
treinou com 60% dos dados, porque um fold inteiro foi reservado para acompanhar o treino. O 3a recebeu a
imagem redimensionada sem preservar a proporção, o que deforma parte das lesões.

**[§4 — Dependência de informação humana]**
Os modelos 3b, 3e, 3f e 3g usam a máscara desenhada pelo especialista no momento do teste, e o 3g e o
*stacking* usam também o BI-RADS. No BUS-BRA, as máscaras foram desenhadas por uma única especialista, de
modo que não foi possível medir a variação real entre anotadores; as alterações da Pista 4 apenas a
simulam. Os resultados descrevem, portanto, um sistema que recebe a lesão já delimitada, e não um sistema
automático.

**[§5 — Análises de explicabilidade]**
As versões alteradas das Pistas 3 e 4 (silhueta, elipse, retângulo) nunca apareceram no treino; parte das
quedas pode refletir estranhamento do modelo diante de uma entrada fora da distribuição, e não só a perda
da informação retirada. A Pista 3 não teve uma região de controle equivalente à da Pista 2. O Grad-CAM foi
calculado apenas no fold 1. A análise do aparelho Toshiba contou com 71 lesões benignas, e as diferenças
dentro de cada categoria BI-RADS não foram significativas; o resultado é um indício, e não uma prova.

**[§6 — Estatística e generalização]**
Os IC das proporções por categoria BI-RADS e do ponto BI-RADS ≥ 4 no BUS-BRA usaram o método de Wilson,
que trata as duas vistas da mesma paciente como independentes e, por isso, é um pouco estreito. O teste de McNemar também contou imagens, e seus valores de p podem estar otimistas pela mesma razão.
O teste externo usou um único banco, de um único serviço, com 252 lesões, o que limita a precisão das estimativas
(IC com amplitude de 0,09 a 0,14 na AUC) e a generalização para outros aparelhos e populações; como a planilha do Breast-Lesions-USG não informa
o aparelho de cada imagem, o efeito do aparelho não pôde ser testado no banco externo. Não foram avaliadas a
calibração das probabilidades nem outras variáveis clínicas, como a idade, ausente em 41 das 252 lesões do
banco externo.

---

## 5 Conclusão

Modelos de aprendizado profundo treinados no BUS-BRA perderam desempenho em um banco externo, mas o
modelo que recebe o recorte da lesão com a sua máscara (3f) manteve AUC de 0,867 no Breast-Lesions-USG,
acima da categoria BI-RADS agrupada em 2/3/4/5 (0,813) e abaixo do BI-RADS com as subcategorias 4a, 4b e 4c
(0,930). A combinação do 3f com o BI-RADS chegou a 0,911 e teve a menor queda entre os bancos. Nos dois bancos,
os erros se concentraram nas categorias em que o especialista também tem dúvida. As intervenções na imagem mostraram
que um bom desempenho pode ter motivos diferentes: o modelo de imagem inteira não dependia especificamente
da lesão e carregava um sinal do aparelho, enquanto o modelo com recorte, no BUS-BRA, se apoiava sobretudo
na forma da lesão, um critério clínico que, no entanto, vem da máscara desenhada pelo especialista.

Avaliar um modelo de ultrassonografia mamária exige, portanto, mais do que uma AUC alta: exige teste em
outro banco, comparação com o especialista e verificação, com intervenções controladas, de que o modelo
usa a lesão. Como próximos passos, propomos substituir a máscara manual por uma segmentação automática e
medir o efeito, escolher e recalibrar o limiar para alta sensibilidade em cada serviço, separar desde o
início um conjunto de teste que não participe do desenvolvimento e avaliar o modelo em mais bancos e
aparelhos.

---

## Por que assim

1. **4.4 fala em biópsias, não em AUC.** É a língua do leitor clínico e da professora. "87 × 48 × 54
   biópsias benignas; 0 × 14 × 7 cânceres perdidos" decide a discussão em uma linha.
2. **4.4 não promete uso clínico.** Diz o que *faltaria* para um uso. Isso é o item 40 do CLAIM, e evita
   o exagero mais comum em artigo de IA médica.
3. **4.5 em blocos por tipo de limitação**, do mais grave (viés de verificação, que afeta a comparação
   principal) ao mais técnico. Cada bloco diz **o que** limita e **para que lado** o resultado pode estar
   errado ("superestimadas", "otimista", "estreito").
4. **Assumir antes que o revisor aponte.** O resize do 3a, a última época e a seleção sequencial são
   pontos que a professora pode perguntar. Escritos por você, mostram domínio; descobertos por ela,
   parecem descuido.
5. **A Conclusão não traz número novo** e não repete a Discussão: responde às perguntas e diz o que fazer
   depois.

## ⚠ Para conferir antes de usar

- **"81 de 139" benignas entre as BI-RADS 4 do externo:** 4a 43 + 4b 30 + 4c 8 = 81 benignas, de 44 + 46 +
  49 = 139 lesões (Tabela 1 / `erro_por_birads.csv`). Confira se a Tabela 1 traz esses números.
- **Contagens do 4.4 §1** (87, 48, 14, 54, 7): BI-RADS ≥ 4 com 67 VN de 154 → 87 FP; 3f com 106 VN → 48
  FP e 84 VP → 14 FN; *stacking* com especificidade 0,649 → 100 VN → 54 FP, e sensibilidade 0,929 → 91
  VP → 7 FN.
- **"IC de até ±0,05 na AUC":** o IC do 3f no externo vai de 0,819 a 0,911 (±0,046), e o do 3a, de 0,594 a
  0,734 (±0,07). Se preferir exato, escreva "IC com amplitude de 0,09 a 0,14".
- **O resize do 3a** já está dito na 2.4. Aqui é só uma frase; não explique de novo.
- **Mask_other:** 7 lesões do Breast têm uma segunda máscara que não usamos. Se a 2.2 já diz isso, não
  precisa repetir aqui.
- **4.4 §2, "segunda opinião nas BI-RADS 4":** combine com a frase final da 4.3 ("sistema de segunda
  opinião"), para não dizer a mesma coisa duas vezes com palavras diferentes.
