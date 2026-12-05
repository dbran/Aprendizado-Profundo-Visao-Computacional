# Auditoria: IC por paciente, stacking 3f + BI-RADS, seleção sequencial e sensibilidade à máscara

> Feito em 01/12/2026. Números gerados por `scripts/ic_paciente_e_stacking.py` (numpy + pandas, sem
> retreino; bootstrap com 2.000 reamostragens **por paciente**, semente 42). Saídas em
> `resultados/ic_paciente.csv`, `resultados/stacking_auditoria.csv` e `resultados/diferencas_pareadas.csv`.
> O teste de sensibilidade à máscara está em `experimento_mascara_3f.py` e precisa rodar no seu Mac
> (usa TensorFlow): `.conda/bin/python experimento_mascara_3f.py`.

---

## 1. Auditoria do stacking (AUC 0,946)

**O que foi conferido.** O código original do stacking não está no repositório. Ele foi refeito do zero
a partir da descrição do relatório (regressão logística sobre a probabilidade do 3f e o BI-RADS,
treinada nos quatro folds de fora e avaliada no fold de teste).

| Fold | 3f | BI-RADS | Stacking (refeito) | Stacking (relatório) |
|---|---|---|---|---|
| 1 | 0,965 | 0,909 | 0,977 | 0,977 |
| 2 | 0,946 | 0,922 | 0,969 | 0,968 |
| 3 | 0,919 | 0,858 | 0,924 | 0,924 |
| 4 | 0,886 | 0,885 | 0,925 | 0,922 |
| 5 | 0,927 | 0,871 | 0,936 | 0,937 |
| **Média ± DP** | **0,929 ± 0,030** | 0,889 ± 0,026 | **0,946 ± 0,025** | 0,946 ± 0,026 |

**Veredito: o 0,946 se confirma.** As diferenças na terceira casa vêm de detalhes da regressão (aqui
usei o logit da probabilidade e nenhuma regularização relevante). O procedimento é fora do fold de
verdade: a regressão de cada rodada nunca vê os rótulos do fold avaliado. Os coeficientes são estáveis
entre os folds (BI-RADS 1,46 a 1,74; logit do 3f 0,37 a 0,45).

**O que faltava e agora existe:**
- **Teste de significância:** o stacking supera o 3f em +0,019 de AUC (IC 95% +0,012 a +0,028), com
  bootstrap pareado por paciente. A diferença é pequena, mas consistente: aparece nos 5 folds.
- **O teste que importa: o stacking no banco externo.** Treinei a regressão em todo o BUS-BRA e apliquei
  no Breast-Lesions-USG sem nenhum ajuste:

| Teste externo (252 lesões) | AUC (IC 95%) |
|---|---|
| 3f | 0,867 (0,819–0,911) |
| BI-RADS agrupado (2/3/4/5) | 0,813 (0,773–0,852) |
| **3f + BI-RADS (stacking)** | **0,911 (0,872–0,945)** |
| BI-RADS com 4a/4b/4c | 0,930 (0,897–0,957) |

  O stacking **ganha +0,044 do 3f também no banco externo** (IC +0,023 a +0,069). Ou seja, a
  complementaridade entre imagem e BI-RADS **generaliza**: não é artefato do BUS-BRA. Mas ele **não supera
  o especialista com as subcategorias 4a/4b/4c** (−0,018; IC −0,046 a +0,008, sem diferença).

- **Cuidado:** no limiar de 0,5, o stacking no banco externo tem sensibilidade 0,929 e especificidade
  0,649. A AUC generaliza, mas a calibração muda entre bancos (o Breast tem mais BI-RADS 4).

**Ressalva que continua valendo:** a ideia do stacking surgiu depois de ver que o 3g não aproveitou o
BI-RADS. É uma análise complementar, não um modelo planejado de antemão. Dizer isso no texto.

---

## 2. Intervalos de confiança por paciente

**Por que por paciente:** 811 das 1.064 pacientes do BUS-BRA têm duas imagens da mesma lesão (conferi:
o rótulo é sempre o mesmo nas duas). Reamostrar imagens trataria as duas vistas como independentes e
daria intervalos estreitos demais. Reamostrando pacientes, as duas vistas entram ou saem juntas.

### Tabela para o artigo (Tabela 3 ou 4)

| Modelo | AUC média dos folds ± DP | AUC agrupada (IC 95% por paciente) | Sensibilidade (IC 95%) | Especificidade (IC 95%) |
|---|---|---|---|---|
| 3a | 0,781 ± 0,032 | 0,772 (0,745–0,799) | 0,586 (0,539–0,631) | 0,808 (0,781–0,833) |
| 3b | 0,793 ± 0,012 | 0,788 (0,761–0,815) | 0,603 (0,557–0,648) | 0,835 (0,812–0,857) |
| 3c | 0,761 ± 0,032 | 0,738 (0,707–0,768) | 0,432 (0,386–0,477) | 0,860 (0,837–0,882) |
| 3d | 0,706 ± 0,045 | 0,687 (0,656–0,718) | 0,208 (0,169–0,246) | 0,933 (0,917–0,948) |
| 3e | 0,907 ± 0,044 | 0,903 (0,883–0,923) | 0,797 (0,758–0,834) | 0,889 (0,868–0,909) |
| **3f** | **0,929 ± 0,030** | **0,922 (0,904–0,939)** | 0,774 (0,733–0,813) | 0,918 (0,900–0,935) |
| 3g | 0,927 ± 0,029 | 0,923 (0,905–0,939) | 0,797 (0,759–0,835) | 0,912 (0,893–0,929) |
| BI-RADS (especialista) | 0,889 ± 0,026 | 0,889 (0,871–0,906) | — | — |
| 3f + BI-RADS (stacking) | 0,946 ± 0,025 | 0,941 (0,926–0,956) | 0,832 (0,794–0,867) | 0,907 (0,886–0,927) |

**Teste externo** (uma lesão por paciente, bootstrap simples): 3f AUC 0,867 (0,819–0,911),
sensibilidade 0,857 (0,785–0,924), especificidade 0,688 (0,615–0,760); 3g AUC 0,862 (0,816–0,906).
**Isso resolve o ⚠ "IC do 3f e do 3g no Breast ainda não calculado".**

**Duas AUCs diferentes, as duas certas.** A "média dos folds" é o que o enunciado pede (média ± DP). A
"agrupada" junta as 1.875 previsões numa curva só e é um pouco menor, porque os cinco modelos não têm
exatamente a mesma escala de probabilidade. Sugestão: média ± DP na tabela principal e a agrupada com
IC ao lado, dizendo isso em uma frase na 2.8.

**AUC por paciente** (uma nota por paciente, média das duas vistas): 3f 0,932 e 3g 0,934 (n = 1.064).
Combinar as duas vistas melhora um pouco a discriminação, o que faz sentido clínico: o radiologista
também olha mais de uma incidência.

### Diferenças pareadas (bootstrap por paciente)

| Comparação | Banco | Diferença de AUC (IC 95%) | Leitura |
|---|---|---|---|
| 3f − 3g | BUS-BRA | −0,001 (−0,005 a +0,004) | iguais |
| 3f − 3e | BUS-BRA | +0,019 (+0,004 a +0,035) | o 3f é melhor em AUC |
| 3f − 3a | BUS-BRA | +0,150 (+0,122 a +0,178) | o 3f é muito melhor |
| 3f − BI-RADS | BUS-BRA | +0,033 (+0,016 a +0,051) | o 3f supera o especialista |
| 3f − BI-RADS agrupado | Breast | +0,054 (+0,003 a +0,105) | o 3f supera, no limite |
| 3f − BI-RADS com 4a/4b/4c | Breast | −0,063 (−0,106 a −0,019) | o especialista é melhor |
| 3f − 3g | Breast | +0,005 (−0,005 a +0,015) | iguais |

**Atenção a uma aparente contradição com o McNemar:** o McNemar não achou diferença entre 3f e 3e
(p = 1,000), e o bootstrap acha (+0,019). Os dois testes respondem a perguntas diferentes: o McNemar
compara **acertos no limiar de 0,5**, e a AUC compara a **ordenação das probabilidades em todos os
limiares**. Escrever assim: "o 3f ordena melhor os casos (AUC), mas, no limiar fixo de 0,5, os dois
acertam praticamente as mesmas imagens".

---

## 3. Texto para as seções do artigo

**Para a 2.8 (Avaliação) — parágrafo de incerteza:**
Todas as métricas do BUS-BRA foram calculadas sobre o fold de teste de cada rodada e resumidas como média
± desvio padrão dos cinco folds; o fold de ajuste serviu apenas para acompanhar a perda durante o treino.
Como a maioria das pacientes contribuiu com duas imagens da mesma lesão, os intervalos de confiança de
95% foram obtidos por *bootstrap* por paciente (2.000 reamostragens): a cada reamostragem, sorteiam-se
pacientes com reposição, e todas as suas imagens entram juntas. O mesmo procedimento, de forma pareada,
foi usado para comparar a AUC de dois modelos. No teste externo, que tem uma lesão por paciente, usou-se
*bootstrap* simples.

**Para a 4.5 (Limitações) — seleção sequencial:**
Os sete modelos foram desenvolvidos em sequência, e cada nova versão foi desenhada depois de conhecidos
os resultados da anterior nos mesmos folds de teste. O 3e, por exemplo, mudou quatro fatores ao mesmo
tempo em relação ao 3c. Por isso, a escolha do 3f como melhor modelo usou os próprios dados de avaliação,
e sua AUC na validação cruzada (0,929) pode estar levemente otimista. O teste externo não sofre desse
problema, porque nenhuma decisão passou por ele: a queda para 0,867 no Breast-Lesions-USG inclui tanto a
mudança de população quanto esse otimismo, e não é possível separar as duas parcelas. Um conjunto de
teste interno reservado desde o início, ou uma validação cruzada aninhada, evitaria a questão em
trabalhos futuros. A análise de *stacking* (3f + BI-RADS) tem a mesma natureza: foi proposta depois de
observado o resultado do 3g e deve ser lida como exploratória, embora seu ganho se mantenha no teste
externo.

---

## ⚠ Correções em material antigo

- `comparacao_item7.md` e o relatório dizem stacking 0,946 ± 0,026; refeito dá ± 0,025. Diferença de
  arredondamento, mas use um valor só no artigo.
- Se o artigo citar a frase "3f e 3e não diferem", completar com "no limiar de 0,5 (McNemar)", porque em
  AUC eles diferem.

---

## 4. Sensibilidade do 3f à máscara manual (Pista 4)

> Rodado pela Denise em 01/12/2026 com `experimento_mascara_3f.py`. Saídas:
> `resultados/experimento_mascara_3f.csv`, `..._por_fold.csv`, `..._probs.npz` e as figuras
> `resultados/graficos/mascara_3f_auc.png` e `mascara_3f_exemplo.png`.
> ✅ Conferido: a versão "original" repete as previsões salvas nos 5 folds do BUS-BRA e no
> Breast-Lesions-USG (diferença máxima de 1,19 × 10⁻⁷, só arredondamento). É exatamente o modelo do artigo.

| Máscara | AUC BUS-BRA (média ± DP) | Sensibilidade | Especificidade | Decisões que mudaram | Área (× original) | AUC teste externo |
|---|---|---|---|---|---|---|
| Original (especialista) | 0,929 ± 0,030 | 0,774 | 0,918 | — | 1,00 | 0,867 |
| Contorno 10% mais folgado | 0,923 ± 0,029 | 0,766 | 0,905 | 6,3% | 1,23 | 0,869 |
| Contorno 20% mais folgado | 0,914 ± 0,031 | 0,713 | 0,922 | 7,6% | 1,49 | 0,865 |
| Contorno 10% mais justo | 0,908 ± 0,041 | 0,649 | 0,946 | 8,3% | 0,79 | 0,865 |
| Contorno 20% mais justo | 0,874 ± 0,032 | 0,514 | 0,949 | 13,2% | 0,59 | 0,852 |
| Elipse de mesma área e orientação | 0,795 ± 0,076 | **0,031** | 0,998 | 29,5% | 1,02 | 0,785 |
| Retângulo (sem formato) | 0,725 ± 0,031 | 0,623 | 0,670 | 31,7% | 1,41 | 0,835 |

### O que os números dizem

1. **Pequenas diferenças de contorno custam pouco, sobretudo para fora.** Um contorno 10% mais folgado
   reduz a AUC em apenas 0,009 (IC 95% −0,015 a −0,002) e não muda a sensibilidade (−0,008; IC −0,030 a
   +0,015). A queda é pequena, mas detectável: o modelo não é indiferente ao contorno, apenas pouco
   afetado por variações do tamanho esperado entre dois anotadores. (Ver a tabela de IC pareado abaixo.)

2. **Encolher o contorno derruba a sensibilidade.** Com o contorno 20% mais justo, a sensibilidade cai
   de 0,774 para 0,514, enquanto a especificidade sobe. A erosão apaga primeiro as pontas e
   reentrâncias do contorno, e a figura de exemplo mostra isso: a lesão maligna perde a projeção
   irregular da direita e a probabilidade cai de 0,96 para 0,34. **O modelo lê a irregularidade da
   margem como sinal de malignidade**, que é exatamente o critério do BI-RADS (margem não circunscrita,
   espiculada).

3. **A elipse é o resultado mais forte.** Trocando o contorno por uma elipse de mesma posição, área e
   orientação, a sensibilidade vai a **0,031**: o modelo passa a chamar quase todas as lesões malignas de
   benignas. Uma lesão oval e lisa é o retrato do nódulo benigno no BI-RADS, e o 3f "acredita" no
   desenho mais do que na textura que está dentro dele. A AUC ainda fica em 0,795 porque a ordenação
   aproveita o que sobra (tamanho, orientação e textura), mas no limiar de 0,5 o modelo fica cego para
   o câncer.

4. **O retângulo tira todo o formato e a AUC cai para 0,725.** Ela continua acima do acaso porque a
   textura dentro do recorte ainda está lá. Juntando com a Pista 3 (sem textura: 0,924), o quadro fica
   coerente: no BUS-BRA, **o formato desenhado carrega a maior parte da decisão, e a textura, uma parte
   menor**.

5. **No banco externo, o modelo depende bem menos da máscara.** As erosões e dilatações praticamente
   não mudam a AUC (0,852 a 0,869), e o retângulo cai só 0,032 (de 0,867 para 0,835), contra 0,204 no
   BUS-BRA. **Hipótese** (não testada): parte da vantagem do formato no BUS-BRA vem do **estilo de
   desenho da única anotadora**, que o modelo aprendeu junto com a anatomia; num banco com outro
   anotador, esse sinal vale menos, e o modelo se apoia mais na textura. Isso ajudaria a explicar parte
   da queda de 0,929 para 0,867 no teste externo.

### ⚠ Cuidados para o texto

- **Erosão e dilatação mudam também o recorte.** Como o recorte sai da máscara, encolher a máscara
  aproxima o zoom e tira tecido em volta; dilatar faz o contrário. O experimento mede o efeito da máscara
  **inteira** (contorno + recorte + escala), que é o que mudaria na prática com outro anotador, e não o
  do contorno isolado. Dizer isso no Método.
- **Entradas fora da distribuição.** Elipses perfeitas e retângulos nunca apareceram no treino. Parte
  da queda pode ser estranhamento do modelo, e não só perda de informação. Vale uma frase nas Limitações.
- **Achado lateral, a conferir: calipers.** Na figura de exemplo aparecem cruzes brancas (marcadores de
  medida do aparelho) na borda da lesão. O levantamento de literatura deixou em aberto se o BUS-BRA tem
  calipers; esta imagem diz que pelo menos algumas têm. Se o examinador mede mais as lesões suspeitas,
  isso pode ser mais um atalho. Contar numa amostra (ex.: 100 imagens) antes de afirmar qualquer coisa.
- **Figura para o artigo:** o eixo começa em 0,4, o que exagera as diferenças entre as barras. Para o
  artigo, usar eixo a partir de 0 ou trocar por pontos com barra de erro.

### Texto para o artigo

**Para a 2.8 (Avaliação), na parte das pistas:**
Para medir quanto o 3f depende da máscara desenhada pelo especialista, cada imagem de teste foi
reclassificada com a máscara alterada de seis formas: contorno 10% e 20% mais justo (erosão) ou mais
folgado (dilatação), em proporção ao raio equivalente da lesão; uma elipse de mesma posição, área e
orientação, que remove os detalhes da margem; e o retângulo do recorte, que remove todo o formato. Como o
recorte é calculado a partir da máscara, cada alteração muda também o recorte e a escala da lesão,
simulando a máscara de outro anotador. Nenhum modelo foi retreinado; no BUS-BRA, cada imagem foi
classificada pelo modelo do fold em que estava no teste.

**Para a 3.5 (Resultados), como Pista 4:**
O 3f tolerou contornos mais folgados (AUC 0,923 e 0,914 com dilatação de 10% e 20%), mas perdeu
sensibilidade quando o contorno foi encolhido (de 0,774 para 0,514 com erosão de 20%), alteração que
remove primeiro as irregularidades da margem. Ao trocar o contorno por uma elipse de mesma área e
orientação, a sensibilidade caiu para 0,031, e 29,5% das decisões mudaram; sem nenhum formato
(retângulo), a AUC caiu para 0,725 (Figura X). No teste externo, o modelo foi bem menos sensível às
mesmas alterações: a AUC variou de 0,852 a 0,869 com erosão e dilatação, e caiu apenas para 0,835 com o
retângulo.

**Para a 4.3 (Discussão), uma frase-chave:**
O 3f olha a lesão, mas decide em boa parte pelo contorno que o especialista desenhou: uma lesão
maligna redesenhada como elipse lisa passa a ser lida como benigna. Isso é coerente com o BI-RADS, em que
a margem irregular é sinal de malignidade, mas significa que o desempenho do modelo depende da qualidade
e do estilo do desenho, e não apenas da imagem.
