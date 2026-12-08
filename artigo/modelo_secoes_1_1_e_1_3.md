# Versão modelo — 1.1 Contexto clínico e uso pretendido · 1.3 Objetivos e hipóteses

> 06/12/2026. CLAIM 2024: item 3 (contexto e uso pretendido, 1.1) e item 4 (pergunta, hipóteses e
> objetivos, 1.3). A 1.2 (Trabalhos relacionados) já está em `modelo_secao_1_2_trabalhos_relacionados.md`
> e fica entre as duas.
>
> **Amarrações:** a 1.1 termina no papel pretendido (segunda opinião), que é a mesma frase-síntese da 4.3
> e da 4.4. A 1.3 parte da lacuna da 1.2 (§5) e traz **três objetivos na ordem dos Resultados**, que são
> as mesmas três perguntas que a 4.1 §1 responde.

---

## 1.1 Contexto clínico e uso pretendido

**[§1 — O problema clínico]**
O câncer de mama é o câncer mais frequente entre as mulheres no Brasil e no mundo, e o diagnóstico em
estágio inicial é o que mais influencia o prognóstico. A ultrassonografia é o exame complementar à
mamografia na avaliação de nódulos, sobretudo em mamas densas e em mulheres jovens, por ser acessível, não
usar radiação e permitir avaliar a lesão em tempo real. Seu resultado, porém, depende de quem examina:
a aquisição da imagem e a interpretação variam entre profissionais e entre aparelhos.

**[§2 — O BI-RADS e a zona de dúvida]**
Para padronizar a interpretação, o laudo classifica cada lesão em uma categoria BI-RADS, que resume a
suspeita de malignidade a partir de descritores como forma, orientação e margem (ACR, 2013). As categorias
2 e 3 indicam lesões benignas ou provavelmente benignas, acompanhadas sem biópsia; a categoria 5, lesões
altamente suspeitas; e a categoria 4, a faixa intermediária, em que a probabilidade de câncer vai de pouco
mais de 2% a menos de 95% e a biópsia é recomendada. É nessa faixa que se concentram tanto as biópsias de
lesões benignas quanto a discordância entre examinadores na atribuição dos descritores (LAZARUS et al.,
2006).

**[§3 — Papel pretendido da IA]**
Modelos de aprendizado profundo podem oferecer uma segunda leitura da imagem, com o mesmo critério em
qualquer serviço. O papel pretendido neste trabalho é o de **segunda opinião** para o especialista, e não
o de substituto: o modelo recebe a imagem da lesão já identificada pelo examinador e devolve uma
probabilidade de malignidade, que pode ser comparada e combinada com a categoria BI-RADS do laudo. Para
esse papel, não basta que o modelo acerte no banco em que foi treinado: é preciso saber se ele mantém o
desempenho em outro serviço e se acerta pelos mesmos motivos que justificariam a confiança do
especialista.

> 08/12: o §4 (atalhos) foi retirado da 1.1 — a 1.2, §4, já apresenta o conceito com Geirhos, Zech e DeGrave.

---

## 1.3 Objetivos e hipóteses

**[§1 — Pergunta e objetivo geral]**
Este trabalho pergunta se modelos de aprendizado profundo treinados no BUS-BRA para classificar lesões
mamárias em benignas ou malignas na ultrassonografia mantêm o desempenho em um banco externo, o
Breast-Lesions-USG, como suas previsões se comparam e se combinam com a categoria BI-RADS do especialista
e em que parte da imagem se apoiam. O objetivo geral é avaliar esses modelos indo além do desempenho:
verificar como seus erros se relacionam com a avaliação do especialista e se eles se apoiam na lesão.

**[§2 — Objetivos específicos e hipóteses]**
Os objetivos específicos, na ordem em que aparecem nos Resultados, foram:

1. **Desempenho e generalização.** Comparar modelos com entradas diferentes (imagem inteira, só a máscara,
   imagem com a lesão isolada pela máscara e recorte da lesão) na validação cruzada do BUS-BRA e testar
   três deles (3a, 3f e 3g), sem nenhum ajuste, no banco externo (Seções 3.1 e 3.2). *Hipóteses:* o modelo com o recorte da lesão alcançaria AUC compatível com a das
   linhas de base publicadas para o BUS-BRA (cerca de 0,92), e todos os modelos perderiam desempenho no
   banco externo, mais o de imagem inteira que o de recorte.
2. **Comparação com o especialista.** Comparar os modelos com a categoria BI-RADS do especialista, avaliar
   a combinação das duas fontes e medir o erro em cada categoria BI-RADS (Seções 3.3 e 3.4).
   *Hipótese:* os erros dos modelos se concentrariam nas categorias de maior incerteza do especialista,
   sobretudo no BI-RADS 4.
3. **O motivo do acerto.** Verificar, com mapas Grad-CAM e intervenções controladas na imagem, se os modelos se apoiam na
   lesão ou em atalhos, como o fundo da imagem e o aparelho, e quanto o modelo com recorte depende da
   máscara desenhada pelo especialista (Seções 3.5 e 3.6). *Hipótese:* o modelo de imagem inteira usaria
   informação fora da lesão, enquanto o de recorte se apoiaria na forma da lesão.

---

## Por que assim

1. **1.1 vai do geral ao específico em três passos**, como pedia a orientação do esqueleto: câncer de mama
   → ultrassom e BI-RADS → papel da IA. O último parágrafo já anuncia as duas perguntas que a 1.2 vai
   mostrar que estão em aberto (outro serviço; motivo certo).
2. **A categoria 4 ganha um parágrafo** porque ela é o fio do artigo inteiro: é onde o modelo mais erra
   (3.4), onde está a diferença entre os bancos (3.2) e onde a 4.4 propõe o uso.
3. **"Recebe a lesão já identificada"** aparece já na 1.1 de propósito. Assim, a dependência da máscara
   (3.6, 4.5) não surge como surpresa: ela faz parte do uso pretendido desde o início.
4. **Três objetivos = três perguntas da 4.1 = pares de seções dos Resultados** (3.1–3.2, 3.3–3.4,
   3.5–3.6). Um avaliador consegue seguir o artigo inteiro por essa linha.
5. **As hipóteses são as que motivaram o trabalho**, e cada uma é testável pelos números que aparecem
   depois. Note que a hipótese 3 *se confirmou só em parte*: o 3f se apoia na forma, mas a forma vem da
   máscara. É bom que a Discussão mostre isso; não "ajuste" a hipótese para combinar com o resultado.

## ⚠ Para conferir antes de usar

- **Honestidade sobre o que foi planejado antes.** O CLAIM pede hipóteses *a priori*. A análise do
  aparelho Toshiba, o *stacking* e a Pista 4 (máscara) surgiram **durante** o trabalho (depois de
  resultados ou das anotações da professora). Por isso o objetivo 3 fala em "atalhos, como o fundo e o
  aparelho", sem prometer cada análise, e a 2.8 e a 4.5 já chamam o *stacking* de exploratório. Se quiser
  ser ainda mais explícita, acrescente na 2.8: "as análises do aparelho e da máscara foram definidas
  durante o estudo".
- **Referências novas que precisam ser conferidas antes de citar:**
  - **ACR (2013)**, BI-RADS Atlas, 5ª ed. — já está na sua tabela (ISBN 978-1-55903-863-8). A faixa "de
    pouco mais de 2% a menos de 95%" para a categoria 4 é a da 5ª edição; confira no Atlas. A sua tabela
    de referências registra "4 = 9 a 95%", que **não** bate: use o valor do Atlas.
  - **Lazarus et al. (2006)**, *Radiology*, sobre variabilidade entre observadores no léxico BI-RADS de
    ultrassom. Não está na sua tabela: confira DOI e conteúdo antes de citar, ou tire a frase final do §2.
- **Epidemiologia (§1):** "mais frequente entre as mulheres no Brasil e no mundo" é consenso, mas o ideal é
  citar a estimativa do INCA vigente (e, se quiser, o GLOBOCAN). Eu não pus número de casos para não
  inventar: se quiser um número, pegue no site do INCA e cite.
- **"Mamas densas e mulheres jovens" (§1):** é a indicação clássica, mas, se a professora pedir fonte, a
  mesma do ACR serve.
- **O objetivo 1 casa com a Tabela 2 (2.6):** imagem inteira = 3a, 3c, 3d; só a máscara = 3b; lesão
  isolada pela máscara = 3e; recorte = 3f e 3g.
