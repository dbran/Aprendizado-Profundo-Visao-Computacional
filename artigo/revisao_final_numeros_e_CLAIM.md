# Revisão final — números × fontes e checklist CLAIM 2024

> 06/12/2026. Revisão dos 13 arquivos `artigo/modelo_*.md` (1.1 a 5). **O Resumo ainda não existe** e
> não entrou na revisão.
>
> **Como os números foram conferidos:** um script extraiu todos os números decimais de cada modelo de
> seção (453 no total) e procurou cada um nas fontes: os 23 CSVs de `resultados/`, o
> `relatorio_treinos_parte3.md` e o `comparacao_item7.md`. Os que não apareceram foram conferidos à mão.
> Depois, conferi à mão a coerência entre as seções (o mesmo número citado em dois lugares, as remissões
> "Seção X" e "Figura X") e o **método** de cada IC.
>
> **Limite dessa conferência:** o script diz se o número *existe* nas fontes, não se ele está ligado à
> métrica certa. Por isso as seções 3.2 a 3.6 também foram conferidas uma a uma quando foram escritas.

---

## 1. Resultado da conferência dos números

| Arquivo | Números | Sem correspondência direta | Situação |
|---|---|---|---|
| 1.1 e 1.3 | 1 | 0 | ok |
| 1.2 Trabalhos relacionados | 12 | 0 | ok (os de Wang/Bianconi vêm do PDF e da sua tabela; ver ⚠ do arquivo) |
| 2.1 e 2.3 | 1 | 0 | ok |
| 2.2 Dados | 11 | 1 (38,9%) | ok: 98/252 = 38,9% |
| 2.4 a 2.7 | 6 | 2 (0,00001; 1,55) | ok: taxa de aprendizado e peso de classe, do código |
| 2.8 Avaliação | 1 | 0 | ok |
| 3.1 | 40 | 1 (0,226) | ok: perda de treino na 20ª época, conferida no `3f_historicos_10.pkl` |
| 3.2 e 3.3 | 82 | 0 | ok |
| 3.4 | 46 (+ §4 novo) | 0 | ok |
| 3.5 | 61 | 0 | **corrigido** (ver 2a) |
| 3.6 | 71 | 1 (0,704) | ok: sensibilidade com erosão de 20% no externo, saída do `figura9_mascara.py` |
| 4.1 a 4.3 + Tabela 5 | 36 | 0 | ok |
| 4.4, 4.5 e 5 | 14 | 0 | ok |

Também conferi de novo, a partir do `3f_historicos_10.pkl`, as curvas da 3.1: mínimo da perda de
validação na 6ª época (0,341), 0,367 na 20ª, perda de treino 0,226, acurácia de validação entre 0,872 e
0,878 da 8ª à 20ª época, e mínimos por fold nas épocas 12, 3, 6, 4 e 16. Tudo bate.

---

## 2. Correções feitas nesta revisão

**a) IC da Pista 3 no BUS-BRA (erro de método, corrigido).** O `experimento_3f_forma_textura_breast.py`
sorteava **imagens** no *bootstrap* dos dois bancos. No BUS-BRA, isso trata as duas vistas da mesma
paciente como independentes, e a 2.8 e a legenda da Figura 8 dizem "por paciente". Criei
`scripts/ic_pista3_busbra.py` (sorteio por paciente, 2.000 reamostragens, semente 42; nada retreinado),
que grava `resultados/experimento_3f_forma_textura_ic_paciente.csv`. A Figura 8C e o §3 da 3.5 já usam os
valores novos. Os IC ficaram um pouco mais largos e **nenhuma conclusão mudou**:

| Versão (BUS-BRA) | Antes (por imagem) | Agora (por paciente) |
|---|---|---|
| sem textura | +0,001 (−0,006 a +0,009) | +0,001 (−0,007 a +0,010) |
| sem contexto | −0,034 (−0,045 a −0,025) | −0,034 (−0,047 a −0,022) |
| só a forma | −0,014 (−0,024 a −0,003); AUC 0,908 (0,894–0,922) | −0,014 (−0,026 a −0,001); AUC 0,908 (0,891–0,925) |

No Breast-Lesions-USG, o sorteio por lesão já estava certo (uma lesão por paciente).

**b) Subgrupos sem resultado (lacuna, corrigida).** A 2.8, §4, descreve a análise por tipo histológico e
por tamanho da lesão, mas nenhuma seção de Resultados mostrava esses números. Acrescentei o §4 na 3.4,
com os dados de `item6_desempenho_por_grupo.csv`. Principais pontos: o 3f acha 80% dos carcinomas ductais,
mas só 38% dos "outros malignos"; e a sensibilidade sobe de 44% nas lesões menores para 90% nas maiores.

**c) Remissão desatualizada.** A nota da 2.1 dizia "a Seção 3.5 vai mostrar" a dependência da máscara,
que agora está na 3.6. Corrigido para "Seções 3.5 e 3.6".

---

## 3. Pontos para você decidir (não mudei)

1. **Quedas arredondadas.** Na Tabela 4, a queda do 3a é −0,105 e a do 3g, −0,060. Elas foram calculadas
   com os valores não arredondados. Quem fizer a conta com a tabela vai achar −0,104 (0,772 − 0,668) e
   −0,061 (0,923 − 0,862). Ou troque para os valores da conta, ou acrescente na nota da tabela "diferenças
   calculadas antes do arredondamento".
2. **Figuras 1, 2 e 7 não existem ainda, e nenhum texto as cita.**
   - **Figura 1 (fluxograma)** é exigida pelo CLAIM, item 35. Ainda não foi feita.
   - **Figura 2 (exemplos de entrada de cada modelo)** é útil para a 2.4/2.6. Ainda não foi feita.
   - **Figura 7 (subgrupos)** existe, mas com ponto decimal e cores que conflitam com as outras figuras.
   - Opção enxuta: fazer só a Figura 1, mandar a 7 para o apêndice e renumerar as Figuras 8 e 9 para 7 e 8.
3. **Stacking na 2.7** (⚠ que estava aberto em `modelo_secoes_2_4_a_2_7.md`, §3). Conferi no código
   (`scripts/ic_paciente_e_stacking.py`), e a análise foi feita fora do fold. Texto sugerido para a 2.7:
   > Como análise exploratória, a probabilidade do 3f (na escala logit) e a categoria BI-RADS (2 a 5)
   > foram combinadas por regressão logística. Na validação cruzada, a regressão de cada rodada foi
   > ajustada com as previsões fora do fold das outras quatro rodadas e aplicada à rodada restante. Para o
   > teste externo, foi ajustada com todas as previsões fora do fold do BUS-BRA e aplicada sem nenhum
   > ajuste ao Breast-Lesions-USG, com as subcategorias 4a, 4b e 4c agrupadas como 4.
4. **Informações adicionais (CLAIM 42 a 44)** não estão escritas em nenhum lugar. Texto sugerido, no fim
   do artigo:
   > **Disponibilidade de dados e código.** Os dois bancos são públicos (ver Seção 2.2). O código de
   > pré-processamento, treino e análise está disponível em [link do repositório].
   > **Protocolo.** O estudo não teve protocolo registrado previamente.
   > **Financiamento.** [preencher, ou "Não houve financiamento específico."]

   ⚠ O seu repositório no GitHub **não tem o código de treino do 3c, 3d e 3e** (anotado na 2.4–2.7, ⚠ 6).
   Se for citar o link, diga quais modelos estão nele, ou acrescente o código.
5. **Características por partição (CLAIM 36).** A Tabela 1 compara os dois bancos, mas não os 5 folds.
   Uma tabela pequena no apêndice resolveria: n de imagens e pacientes e % de malignas em cada fold. Os
   dados estão em `resultados/dados.csv` (coluna `kFold`), e é rápido gerar.

---

## 4. Checklist CLAIM 2024 — onde está cada item

Legenda: ✅ coberto · ◐ parcial · ✗ falta · NA não se aplica.

| Item | O que pede (resumo) | Onde está | Status |
|---|---|---|---|
| 1 | Título/resumo identifica IA e técnica | Título do esqueleto ("aprendizado profundo") | ✅ |
| 2 | Resumo estruturado | — | ✗ **Resumo ainda não escrito** |
| 3 | Contexto, uso pretendido, papel da IA | 1.1 (§3: segunda opinião), 1.2 | ✅ |
| 4 | Objetivos e hipóteses | 1.3 | ✅ (ver ⚠ do arquivo sobre hipóteses *a priori*) |
| 5 | Retrospectivo ou prospectivo | 2.1 | ✅ |
| 6 | Objetivo e alvo da previsão | 2.1 | ✅ |
| 7 | Fontes de dados | 2.2 | ✅ |
| 8 | Inclusão e exclusão | 2.2 (4 normais excluídos) | ✅ |
| 9 | Pré-processamento, software e versões | 2.4; Python 3.11.15, TensorFlow/Keras 2.21.0 | ✅ |
| 10 | Seleção de subconjuntos | 2.2 | ✅ |
| 11 | Anonimização e aspectos legais | 2.1 §2, 2.2 | ◐ falta decidir a frase sobre comitê de ética (⚠ da 2.1) |
| 12 | Dados faltantes | 2.2 (idade ausente em 41 de 252; não usada) | ✅ |
| 13 | Aquisição (aparelhos) | 2.2, Tabela 1 (Breast: "não informado") | ✅ |
| 14 | Definição do padrão de referência | 2.3 | ✅ |
| 15 | Justificativa e limitações do padrão | 2.3, 4.5 §1 (viés de verificação) | ✅ |
| 16 | Quem anotou e qualificação | 2.3 §2 | ◐ falta o tempo de experiência, se os artigos originais informarem (⚠ da 2.3) |
| 17 | Como o teste foi anotado | 2.3 §2 | ✅ |
| 18 | Variabilidade entre anotadores | 2.3 §2, 4.5 §4 | ✅ (declarada como não medida) |
| 19 | Divisão treino/ajuste/teste | 2.5 | ✅ |
| 20 | Nível da divisão | 2.5 (por paciente) | ✅ |
| 21 | Tamanho pretendido do teste | 2.5 (sem cálculo prévio; banco inteiro) | ✅ |
| 22 | Arquitetura | 2.6, Tabela 2 | ✅ |
| 23 | Bibliotecas, versões, hardware | 2.6 (Apple M4 Pro) | ✅ |
| 24 | Inicialização | Tabela 2 (aleatória × ImageNet) | ✅ |
| 25 | Aumento de dados, parada, hiperparâmetros | 2.7 §1 a §3 | ✅ |
| 26 | Escolha do modelo final | 2.7 §3 (última época) | ✅ |
| 27 | Ensemble | 2.7 §3 (média dos 5 modelos no externo); *stacking* | ◐ falta o parágrafo do *stacking* (texto pronto no item 3 acima) |
| 28 | Métricas e comparação com modelos publicados | 2.8, 4.2, Tabela 5 | ✅ |
| 29 | Incerteza e testes estatísticos | 2.8 §1–§3 | ✅ |
| 30 | Robustez/sensibilidade | 2.8 §9, 3.6 | ✅ |
| 31 | Explicabilidade e validação | 2.8 §5–§10, 3.5 | ✅ |
| 32 | Avaliação interna | 3.1 | ✅ |
| 33 | Teste externo | 3.2, 3.3 | ✅ |
| 34 | Registro | 2.8 §11 | NA (declarado) |
| 35 | Casos incluídos/excluídos (fluxograma) | Figura 1 (2.5), feita em 06/12 | ✅ |
| 36 | Características por partição | Tabela 1 (por banco) | ◐ falta por fold (item 5 acima) |
| 37 | Desempenho em todas as partições | 3.1 (Tabela 3, Figura 3), 3.2, Tabela 4 | ✅ |
| 38 | IC, ROC, subgrupos | Tabelas 3 e 4, Figura 5, 3.4 (BI-RADS, histologia, tamanho), 3.5 (aparelho) | ✅ |
| 39 | Análise de falhas | 3.4, Figura 6 | ✅ |
| 40 | Limitações | 4.5 | ✅ |
| 41 | Implicações práticas | 4.4 | ✅ |
| 42 | Acesso ao protocolo | — | ✗ uma frase (item 4 acima) |
| 43 | Código e dados disponíveis | — | ✗ uma frase + link (item 4 acima) |
| 44 | Financiamento | — | ✗ uma frase (item 4 acima) |

**Resumo do checklist:** 35 ✅, 4 ◐, 4 ✗ e 1 NA (44 itens). Dos que faltam, só o **Resumo**
exige trabalho de verdade. Os outros se resolvem com uma frase.

> ⚠ As descrições dos itens são resumos (a mesma ressalva do `checklist_CLAIM_verificacao.md`). Antes de
> pôr o checklist como apêndice, confira a redação oficial (Tejani et al., 2024), sobretudo dos itens 38
> a 44, cuja numeração pode ter sido resumida de forma diferente aqui.

---

## 5. O que falta para fechar o texto

| O quê | Quem | Tamanho |
|---|---|---|
| Resumo (CLAIM 2) | eu modelo, você reescreve | pequeno |
| ~~Figura 1, fluxograma (CLAIM 35)~~ | feita: `scripts/figura1_fluxograma.py` | — |
| Parágrafo do *stacking* na 2.7 e as três frases finais (42–44) | você cola e ajusta | mínimo |
| Tabela de características por fold, no apêndice (CLAIM 36) | eu gero | pequeno |
| Decidir: quedas arredondadas, Figura 7 no apêndice, comitê de ética | você | decisão |
| Os ⚠ de referências (ACR, Lazarus, Bianconi, Zech, DeGrave, Selvaraju) | você, no PDF ou no DOI | médio |

---

## 6. Figura 1 — fluxograma (feita depois da revisão, 06/12)

Arquivo: `resultados/graficos/fig1_fluxograma.png` (300 dpi), gerado por `scripts/figura1_fluxograma.py`.
O script calcula todas as contagens a partir de `resultados/dados.csv` e da planilha do
Breast-Lesions-USG, e para com erro se alguma não bater (1.875 imagens, 1.064 pacientes, 607 malignas;
256 → 4 normais excluídas → 252 lesões, 154/98, biópsia 197 e acompanhamento 55). Ele também confere que
**nenhuma paciente aparece em dois folds**.

**Legenda sugerida (Seção 2.5):**
**Figura 1.** Fluxo dos dados. À esquerda, o BUS-BRA, dividido nos cinco folds oficiais por paciente; em
cada uma das cinco rodadas, um fold foi o teste, o seguinte serviu para acompanhar o treino e os três
restantes foram o treino. À direita, o Breast-Lesions-USG, usado apenas como teste externo: cada lesão
recebeu a média das probabilidades dos cinco modelos de fold, sem nenhum ajuste. img. = imagens; pac. =
pacientes; mal. = proporção de lesões malignas.

**Bônus para o CLAIM 36:** os números por fold dentro da figura (imagens, pacientes e % de malignas, de
31,6% a 32,8%) já mostram que os folds são equilibrados. Com isso, o item 36 pode passar de ◐ para ✅ sem
tabela extra no apêndice, se você citar a Figura 1 na 2.5.
