# Versão modelo — 2.2 Dados

> Objetivo deste arquivo: mostrar o **estilo** e o **nível de detalhe** esperados numa seção de
> Materiais e Métodos de artigo de IA em imagem médica. Os números foram conferidos em 28/11/2026 nos arquivos
> `resultados/dados.csv` (BUS-BRA) e `data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx`.
> Leia, compare com as anotações ao lado de cada parágrafo e adapte para a sua voz antes de colar no Word.

---

## 2.2 Dados

**[§1 — Fontes]**
Este estudo retrospectivo usou dois bancos públicos de imagens de ultrassom mamário, ambos
disponibilizados já anonimizados pelos autores originais. O BUS-BRA (Gómez-Flores et al., 2024)
reúne 1.875 imagens de 1.064 pacientes atendidas no Instituto Nacional de Câncer (INCA), no Rio de
Janeiro, e foi usado para treino e validação cruzada. O Breast-Lesions-USG (Pawłowska et al., 2024)
reúne 256 exames de pacientes da Polônia e foi reservado exclusivamente como **teste externo**:
nenhuma de suas imagens participou do treino, do ajuste de hiperparâmetros ou da escolha de limiares.

**[§2 — BUS-BRA em detalhe]**
No BUS-BRA, cada imagem contém uma única lesão, acompanhada de máscara de segmentação, categoria
BI-RADS (2 a 5) e diagnóstico confirmado por biópsia. Das 1.064 pacientes, 811 contribuíram com duas
imagens e 253 com uma. A proporção de lesões malignas foi de 32,4% (607 de 1.875). As imagens foram
adquiridas em quatro aparelhos: GE Logiq 7 (902 imagens), GE Logiq 5 (809), Toshiba Aplio 300 (139)
e U-Systems (25). A prevalência de malignidade não foi uniforme entre aparelhos — 49% no Toshiba
contra 30–32% nos GE —, característica que retomamos na investigação de atalhos (Seção 2.X).
Nenhuma imagem foi excluída.

**[§3 — Breast-Lesions-USG em detalhe]**
No Breast-Lesions-USG, cada exame corresponde a uma paciente e a uma imagem. Quatro exames
classificados como normais (BI-RADS 1, sem lesão) foram excluídos, pois a tarefa é distinguir lesões
benignas de malignas; restaram 252 lesões, 38,9% malignas (98 de 252). Diferentemente do BUS-BRA,
este banco subdivide a categoria BI-RADS 4 em 4a, 4b e 4c, e o diagnóstico foi confirmado por biópsia
(197 lesões, incluindo todas as malignas) ou por acompanhamento clínico (55 lesões benignas). O banco
não informa o aparelho de aquisição; o tamanho de pixel varia entre as imagens, o que indica
mais de uma configuração de equipamento. ⚠ Conferir no artigo de Pawłowska et al. se os aparelhos são
citados no texto.

**[§4 — Variáveis usadas e dados faltantes]**
Dos metadados disponíveis, usamos apenas a categoria BI-RADS, informação que o especialista já tem
no momento do exame, antes da biópsia. Histologia e diagnóstico foram excluídos das entradas, pois
derivam do próprio padrão de referência e causariam vazamento do rótulo. As idades estão disponíveis
apenas no Breast-Lesions-USG (ausentes em 41 das 252 lesões) e não foram usadas. Não houve dados
faltantes nas variáveis de entrada: todas as imagens dos dois bancos têm máscara e BI-RADS. A Tabela 1
resume as características dos dois bancos.

---

### Tabela 1 — Características dos bancos de dados

| Característica | BUS-BRA (treino e validação cruzada) | Breast-Lesions-USG (teste externo) |
|---|---|---|
| Origem | INCA, Rio de Janeiro, Brasil | Polônia |
| Pacientes | 1.064 | 252 |
| Imagens (lesões) | 1.875 | 252 |
| Excluídas | 0 | 4 (BI-RADS 1, normais) |
| Benignas / malignas | 1.268 / 607 (32,4% malignas) | 154 / 98 (38,9% malignas) |
| Confirmação do diagnóstico | Biópsia em todas | Biópsia (197) ou acompanhamento (55, benignas) |
| BI-RADS 2 | 562 (1,8% malignas) | 30 (0%) |
| BI-RADS 3 | 463 (6,7%) | 37 (0%) |
| BI-RADS 4 | 693 (59,6%) | 4a: 44 (2,3%) · 4b: 46 (34,8%) · 4c: 49 (83,7%) |
| BI-RADS 5 | 157 (97,5%) | 46 (87,0%) |
| Aparelhos | GE Logiq 7 (902), GE Logiq 5 (809), Toshiba Aplio 300 (139), U-Systems (25) | Não informado |
| Máscara de segmentação | Sim, uma especialista | Sim, um especialista |
| Divisão usada | 5 folds oficiais, separados por paciente (365–385 imagens por fold) | Usado inteiro, só para teste |

Entre parênteses na linha do BI-RADS: porcentagem de malignas dentro da categoria.

---

## Por que o texto foi escrito assim (para você usar nas outras seções)

1. **Cada parágrafo responde a uma pergunta do leitor.** As etiquetas entre colchetes saem na versão
   final, mas ajudam a conferir que nada ficou de fora.
2. **Número sempre com o denominador.** "32,4% (607 de 1.875)" deixa o leitor conferir a conta.
3. **Toda exclusão tem motivo.** "Quatro exames foram excluídos *porque*…". Exclusão sem motivo é o
   que revisor mais pergunta.
4. **O teste externo é descrito como intocado.** A frase "nenhuma de suas imagens participou do treino,
   do ajuste ou da escolha de limiares" é o que dá valor ao resultado externo. Confirme que ela é
   verdadeira no seu código (o limiar de 0,5 foi fixo? nenhum ajuste foi feito olhando o Breast?).
5. **Plantar o que vai ser usado depois.** A prevalência diferente no Toshiba aparece aqui como fato,
   sem interpretação. A interpretação (atalho) fica para Resultados e Discussão.
6. **Termos padronizados:** "padrão de referência", "teste externo", "ajuste".

## ⚠ Pontos para você confirmar antes de usar

- Período de coleta dos dois bancos (não está nos arquivos locais; ver os artigos originais).
- Se o Breast-Lesions-USG cita os aparelhos no artigo (o Excel não tem essa coluna).
- Nome da instituição polonesa, se o artigo informar.
- Sete exames do Breast têm máscara de "outra lesão" (`Mask_other_filename`). Usamos só a máscara do
  tumor? Se sim, vale uma frase.
