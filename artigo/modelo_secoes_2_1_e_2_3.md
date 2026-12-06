# Versão modelo — 2.1 Desenho do estudo e 2.3 Padrão de referência

> Mesmo formato do `modelo_secao_2_2_dados.md`: o texto mostra **estilo e nível de detalhe**, as
> etiquetas entre colchetes dizem o assunto de cada parágrafo, e os ⚠ marcam o que precisa ser
> conferido. Leia, compare e reescreva com a sua voz antes de colar no Word.
> Fontes usadas: enunciado (`Instruções para o trabalho.pdf`), `modelo_secao_2_2_dados.md`,
> `artigo/artigo_esqueleto.docx`, `artigo/levantamento_literatura.md`.

---

## Título — três opções (o título ou o resumo precisa dizer que é IA e nomear a técnica)

1. **Acertar pelo motivo certo: redes neurais convolucionais para classificar lesões mamárias no
   ultrassom, com teste externo e investigação de atalhos**
2. **O que a rede neural olha? Aprendizado profundo para malignidade de lesões no ultrassom mamário,
   do BUS-BRA a um banco externo**
3. **Classificação de lesões mamárias no ultrassom com aprendizado profundo: desempenho, teste externo
   e aprendizado por atalhos** (a versão sóbria)

A opção 1 carrega a tese do trabalho no título. A 3 é a mais segura se a professora preferir formato
clássico.

---

## 2.1 Desenho do estudo

**[§1 — O estudo]**
Trata-se de um estudo retrospectivo de desenvolvimento e avaliação de modelos de aprendizado profundo,
com um componente exploratório de explicabilidade. A tarefa é classificar lesões mamárias em imagens de
ultrassom como benignas ou malignas, tendo como padrão de referência o diagnóstico confirmado por biópsia
ou por acompanhamento clínico (Seção 2.3). Os modelos foram desenvolvidos e avaliados por validação
cruzada em um banco brasileiro (BUS-BRA) e depois aplicados, sem nenhum ajuste, a um banco de outro país
(teste externo). Além do desempenho, o estudo investiga se os modelos chegam à resposta pela lesão ou
por atalhos presentes na imagem, como o contexto fora da lesão e o aparelho de aquisição. O uso
pretendido é o de **segunda opinião** para o especialista que interpreta o exame, e não o de substituto
do laudo.

**[§2 — Dados públicos e ética]**
Foram usados apenas dados públicos, disponibilizados já anonimizados pelos autores originais, sem
contato com pacientes nem acesso a informações identificáveis.
⚠ Conferir com a professora se o artigo precisa de declaração sobre comitê de ética. Pesquisas só com
bancos públicos e sem identificação costumam ser dispensadas de registro no sistema CEP/Conep
(Resolução CNS nº 510/2016, art. 1º, parágrafo único) — conferir o inciso exato antes de citar.

> **Por que assim:** o §1 responde às quatro perguntas que o revisor faz logo no início — que tipo de
> estudo, qual a tarefa, contra o que se mede o acerto e para que serve. A frase do "segunda opinião"
> aparece aqui pela primeira vez e volta na Discussão (4.4): é o fio que amarra o artigo.

---

## 2.3 Padrão de referência

**[§1 — O rótulo e por que ele]**
O padrão de referência foi o diagnóstico benigno ou maligno informado pelos autores de cada banco. No
BUS-BRA, todas as lesões têm confirmação por biópsia (Gómez-Flores et al., 2024). No Breast-Lesions-USG,
197 lesões foram confirmadas por biópsia, incluindo todas as 98 malignas, e 55 lesões benignas foram
confirmadas por acompanhamento clínico (Pawłowska et al., 2024). A histopatologia é a referência mais
confiável para malignidade; o acompanhamento é a conduta aceita para lesões de baixa suspeita, mas deixa
uma pequena chance de um maligno de crescimento lento ter sido rotulado como benigno.
⚠ Conferir no artigo de Pawłowska et al. o tempo mínimo de acompanhamento (ex.: 2 anos) e citar.

**[§2 — Quem anotou]**
Nos dois bancos, as máscaras de segmentação e a categoria BI-RADS foram definidas por um único
especialista: uma ultrassonografista sênior no BUS-BRA e um radiologista experiente em ultrassom mamário
no Breast-Lesions-USG. Nenhum dos bancos informa medida de concordância entre ou dentro de anotadores,
o que tratamos como limitação (Seção 4.5). As anotações foram usadas como fornecidas: não houve
reanotação, revisão das máscaras nem correção do BI-RADS por parte deste estudo, e o conjunto de teste
externo foi anotado pelos autores originais com o mesmo tipo de procedimento.
⚠ Conferir nos dois artigos originais o tempo de experiência dos anotadores, se informado.

**[§3 — BI-RADS e máscara não são o rótulo]**
É preciso separar três coisas que aparecem juntas nos bancos. O **rótulo** é o resultado da biópsia ou do
acompanhamento. O **BI-RADS** é a leitura do especialista antes da biópsia: neste estudo ele foi usado
como entrada de um dos modelos (3g) e como linha de base de comparação, nunca como rótulo. A **máscara**
também é trabalho do especialista: nos modelos 3e a 3g ela delimita a região que a rede vê, de modo que o
desempenho desses modelos depende de alguém já ter desenhado a lesão — situação que não existe antes do
exame na prática clínica.

> **Por que assim:** o §3 parece óbvio, mas é o parágrafo que protege o artigo. Ele planta, como fato e
> sem interpretação, as duas coisas que as Seções 3.5 e 3.6 vão mostrar: o 3f decide muito pela **forma da
> máscara** (Pista 3) e o BI-RADS sozinho já tem AUC 0,889. Quando o leitor chegar lá, a pergunta "mas a
> máscara não é do médico?" já foi respondida.

---

## ⚠ Inconsistência para resolver antes de escrever 2.2 e 2.3 de vez

O enunciado diz que o Breast-Lesions-USG tem **256 exames com 266 lesões segmentadas**. A Tabela 1 usa
**252 lesões** (256 − 4 normais), uma por exame. A diferença provavelmente vem das máscaras de "outra
lesão" (`Mask_other_filename`, 7 exames) e de exames com mais de uma lesão. Vale uma frase em 2.2 dizendo
que foi usada **uma lesão por exame (a máscara `_tumor`)** e por quê — senão o revisor compara 266 com 252
e acha que sumiram 14 lesões.
