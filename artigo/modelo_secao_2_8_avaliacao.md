# Versão modelo — 2.8 Avaliação

> Mesmo formato dos outros modelos. **Conferido no código em 02/12/2026**: `bus_bra_funcoes.py`
> (`calcular_metricas_por_fold`, `teste_mcnemar`), `trabalho_itens_6_7.ipynb` (subgrupos),
> `grad_cam.py`, `experimento_apagar_lesao.py` e `_breast.py`, `experimento_3f_forma_textura.py` e
> `_breast.py`, `analise_toshiba.py`, `experimento_mascara_3f.py`, `scripts/ic_paciente_e_stacking.py`
> e `scripts/ic_perturbacoes_mascara.py`.
> A seção descreve **só o método**. Todos os números ficam para a Seção 3.
> Ficou longa de propósito: corte o que a professora não precisar. A ordem de prioridade está no fim.

---

## 2.8 Avaliação

**[§1 — Métricas]**
O desempenho foi medido por seis métricas: AUC (área sob a curva ROC), acurácia, sensibilidade,
especificidade, precisão e F1. A AUC usa a probabilidade de malignidade e não depende de limiar; as
demais usam o limiar fixo de 0,5. No BUS-BRA, todas as métricas foram calculadas sobre o fold de teste
de cada rodada e resumidas como média ± desvio padrão (com n − 1) dos cinco folds; o fold de ajuste foi
usado apenas para acompanhar a perda durante o treino, sem escolher época nem limiar. No teste externo,
cada lesão recebeu a média das probabilidades dos cinco modelos (Seção 2.7). Como referência clínica, a
categoria BI-RADS atribuída pelo especialista foi avaliada como escore ordinal, sem nenhum treino.

**[§2 — Incerteza e comparação entre modelos]**
Como a maioria das pacientes do BUS-BRA contribuiu com duas imagens da mesma lesão, os intervalos de
confiança de 95% foram obtidos por *bootstrap* por paciente, com 2.000 reamostragens: a cada
reamostragem, sorteiam-se pacientes com reposição, e todas as imagens de cada paciente sorteada entram
juntas. Para esses intervalos, as previsões dos cinco folds foram reunidas em uma única curva (AUC
agrupada). No teste externo, que tem uma lesão por paciente, usou-se *bootstrap* simples. Os modelos
foram comparados de duas formas complementares: pelo teste de McNemar com correção de continuidade,
que compara os acertos no limiar de 0,5 sobre as mesmas 1.875 imagens, com correção de Bonferroni para
as nove comparações planejadas; e pela diferença de AUC com *bootstrap* pareado por paciente, que
compara a ordenação das probabilidades em todos os limiares.

**[§3 — Análise exploratória: imagem + BI-RADS por fora da rede]**
Para saber se o BI-RADS acrescenta informação à imagem, mesmo sem ter melhorado o 3g, combinamos a
probabilidade do 3f e a categoria BI-RADS em uma regressão logística (*stacking*). Em cada rodada, a
regressão foi treinada com as previsões e os rótulos dos quatro folds que não eram o de teste e avaliada
no fold de teste. Para o teste externo, a regressão foi treinada com todas as previsões fora do fold do
BUS-BRA e aplicada ao Breast-Lesions-USG sem ajuste, com as subcategorias 4a, 4b e 4c agrupadas em 4.
Essa análise foi proposta depois de conhecido o resultado do 3g e é apresentada como exploratória.

**[§4 — Subgrupos]**
Para localizar onde os modelos erram, o desempenho do 3a, do 3f e do 3g no BUS-BRA foi estratificado
por categoria BI-RADS, tipo histológico (os cinco mais frequentes e os demais agrupados em "outros
benignos" e "outros malignos"), tamanho relativo da lesão (área do retângulo da lesão dividida pela área
da imagem, em quartis) e aparelho de aquisição. As proporções de acerto em cada subgrupo foram
apresentadas com intervalo de confiança de 95% de Wilson, adequado a grupos pequenos. No teste externo,
os erros foram estratificados pelas subcategorias 4a, 4b e 4c. Essas análises são descritivas e não
foram planejadas para testar hipóteses.

**[§5 — Investigação de atalhos: visão geral]**
Uma AUC alta não garante que o modelo decide pela lesão. Por isso, investigamos se os modelos usam
atalhos, isto é, informações da imagem que se associam ao diagnóstico no banco de treino mas não têm
relação causal com ele (Geirhos et al., 2020). Seguimos a lógica de retirar uma pista de cada vez e
observar se o modelo continua acertando. Em todas as análises, nenhum modelo foi retreinado, e cada
imagem do BUS-BRA foi avaliada pelo modelo do fold em que estava no teste.

**[§6 — Pista 1: para onde o modelo olha (Grad-CAM)]**
Geramos mapas Grad-CAM (Selvaraju et al., 2017) para o 3a e o 3f a partir da última camada convolucional,
em relação à classe prevista, para as 376 imagens de teste do fold 1. Para cada imagem, medimos a fração
da ativação que cai dentro da lesão marcada pelo especialista e a comparamos com a fração da imagem
ocupada pela lesão, que é o valor esperado se a atenção fosse distribuída ao acaso.

**[§7 — Pista 2: apagar a lesão (modelo 3a)]**
Cada imagem foi classificada pelo 3a em quatro versões: original; sem a lesão, com a região da lesão
(dilatada em 5 pixels para incluir a borda) pintada com a intensidade média do restante da imagem; só a
lesão, com todo o restante em preto; e controle, em que uma região de mesmo tamanho e formato da lesão,
deslocada meia imagem para longe dela, foi pintada da mesma forma. O controle separa o efeito de retirar
a lesão do efeito de inserir uma mancha artificial. O experimento foi repetido no teste externo com cada
um dos cinco modelos e com a média deles.

**[§8 — Pista 3: forma ou textura (modelo 3f)]**
Como o 3f recebe a imagem já recortada em volta da lesão, a pergunta passa a ser o que, dentro do
recorte, sustenta a decisão. Cada imagem foi classificada em quatro versões, mantendo os três canais
coerentes com o treino: original; sem textura, com o interior da lesão substituído pela sua intensidade
média; sem contexto, com o tecido em volta da lesão em preto; e só a forma, uma silhueta com interior e
fundo lisos. O experimento foi repetido no teste externo.

**[§9 — Pista 4: dependência da máscara manual (modelo 3f)]**
Como o recorte e um dos canais do 3f vêm da máscara desenhada pelo especialista, medimos quanto o
desempenho depende dessa máscara. Cada imagem foi reclassificada com a máscara alterada de seis formas:
contorno 10% e 20% mais justo (erosão) ou mais folgado (dilatação), em proporção ao raio equivalente da
lesão; uma elipse de mesma posição, área e orientação, que remove os detalhes da margem; e o retângulo do
recorte, que remove todo o formato. O recorte, o contraste e os três canais foram recalculados a partir
da máscara alterada, de modo que cada versão simula a máscara de outro anotador. As mudanças de AUC e de
sensibilidade em relação à máscara original foram estimadas com IC de 95% por *bootstrap* pareado (por
paciente no BUS-BRA), nos dois bancos.

**[§10 — Atalho do aparelho (modelo 3a)]**
No BUS-BRA, a proporção de malignas no aparelho Toshiba (49%) é maior que nos aparelhos GE (30–32%), o
que permite um atalho do tipo "Toshiba → maligno". Investigamos esse atalho no 3a de três formas. Primeiro,
comparamos a taxa de falsos positivos entre Toshiba e GE dentro de cada categoria BI-RADS
(padronização), com teste exato de Fisher, para separar o efeito do aparelho do efeito de casos mais
difíceis. Segundo, verificamos se o 3a "reconhece" o aparelho: as 64 ativações da sua penúltima camada
foram usadas como entrada de uma regressão logística para distinguir Toshiba de GE, com validação
cruzada de cinco grupos separados por paciente (*GroupKFold*), avaliada por AUC. Terceiro, verificamos se o
excesso de falsos positivos no Toshiba persiste quando a lesão é apagada (Pista 2). O aparelho U-Systems
(25 imagens) foi excluído dessas comparações por ser pequeno demais.

**[§11 — Registro]**
O estudo não é um ensaio clínico e não teve protocolo registrado previamente.

---

## Por que assim

- **A §1 fecha a porta do vazamento.** A frase "o fold de ajuste foi usado apenas para acompanhar a
  perda, sem escolher época nem limiar" é a resposta à pergunta que o revisor mais faz.
- **A §2 explica por que dois testes.** Sem isso, o leitor estranha quando o McNemar diz "3f = 3e" e o
  bootstrap diz "3f > 3e". Com a frase "acertos no limiar × ordenação em todos os limiares", os dois
  resultados viram complementares, não contraditórios.
- **A §3 se declara exploratória antes de o resultado aparecer.** Isso é honestidade e também proteção.
- **A §5 nomeia o conceito.** "Atalho" é o fio do artigo; defini-lo uma vez no Método permite usar a
  palavra sem explicação nos Resultados e na Discussão.
- **Cada pista diz o que mede e o que controla.** O controle da Pista 2 e a máscara recalculada da
  Pista 4 são as partes que um revisor experiente vai procurar.

## ⚠ Para conferir antes de usar

1. **Referências novas:** Geirhos et al. (2020), *Shortcut learning in deep neural networks* (Nature
   Machine Intelligence), e Selvaraju et al. (2017), *Grad-CAM* (ICCV). Conferir se já estão no
   `levantamento_literatura.md`; se não, incluir.
2. **Pista 1 usa só o fold 1.** Se der tempo, rodar o `grad_cam.py` nos cinco folds. Se não, dizer nas
   Limitações que o Grad-CAM foi quantificado em um fold.
3. **As "nove comparações planejadas" do McNemar.** Duas delas (3f × 3e e 3g × 3e) foram acrescentadas
   depois dos modelos opcionais. "Planejadas" é generoso; "nove comparações" basta.
4. **A 2.7 tinha um ⚠ sobre o stacking**: está resolvido. A §3 acima descreve a análise, conferida em
   01/12 (`auditoria_ic_stacking_limitacoes.md`). A frase do ⚠ pode sair da 2.7.

## Se precisar cortar (do mais para o menos essencial)

§1, §2, §5, §7 (Pista 2) e §9 (Pista 4) são o coração do artigo. Depois vêm §8, §10 e §3. Os candidatos
a cortar ou resumir em uma frase são §4 (subgrupos), §6 (Grad-CAM, que é o mais fraco porque usa um
fold) e §11.
