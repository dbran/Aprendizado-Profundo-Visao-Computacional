# Verificação final — checklist CLAIM 2024

> **Para quando o artigo estiver escrito.** As marcações do CLAIM foram retiradas do esqueleto
> (`artigo_esqueleto.docx`) em 28/11/2026 para não atrapalhar a escrita. Este arquivo guarda o checklist
> para a conferência final: para cada item, achar no texto onde ele está e marcar Sim / Não / NA.
>
> Referência: Tejani AS et al. Checklist for Artificial Intelligence in Medical Imaging (CLAIM): 2024 Update.
> *Radiol Artif Intell.* 2024;6(4):e240300. As descrições abaixo são resumos: conferir a redação exata no
> checklist oficial (anexo do artigo), em especial os itens 38 a 44.
>
> A coluna "Onde no artigo" é a seção prevista no esqueleto; confirmar na versão final.
> Decidir com a professora se o artigo declara que segue o CLAIM (e se este checklist vira apêndice).

## Lembretes que estavam no esqueleto

- **Título ou resumo (item 1):** dizer que é um estudo de IA e nomear a técnica.
- **Padrão de referência (itens 16–18):** um único especialista por banco, sem concordância medida → Limitações.
- **Partição (itens 20–21):** dizer que a divisão é por paciente e que o teste externo é o banco inteiro, sem cálculo de tamanho amostral.
- **Registro (item 34):** não se aplica.

## Checklist

| **Item** | **Seção do CLAIM**             | **O que pede (resumo)**                                              | **Onde no artigo** | **Status** |
|----------|--------------------------------|----------------------------------------------------------------------|--------------------|------------|
| 1        | Título/Resumo                  | Identificar como estudo de IA e nomear a técnica                     | Título             |            |
| 2        | Resumo                         | Resumo estruturado (desenho, dados, divisões, resultados, conclusão) | Resumo             |            |
| 3        | Introdução                     | Contexto científico e clínico, uso pretendido e papel da IA          | 1.1, 1.2           |            |
| 4        | Introdução                     | Objetivos e hipóteses                                                | 1.3                |            |
| 5        | Métodos – Desenho              | Retrospectivo ou prospectivo                                         | 2.1                |            |
| 6        | Métodos – Desenho              | Objetivo do estudo e alvo da previsão                                | 2.1                |            |
| 7        | Métodos – Dados                | Fontes de dados                                                      | 2.2                |            |
| 8        | Métodos – Dados                | Critérios de inclusão e exclusão                                     | 2.2                |            |
| 9        | Métodos – Dados                | Pré-processamento (com software e versões)                           | 2.4                |            |
| 10       | Métodos – Dados                | Seleção de subconjuntos dos dados                                    | 2.2                |            |
| 11       | Métodos – Dados                | Anonimização e conformidade legal                                    | 2.2                |            |
| 12       | Métodos – Dados                | Tratamento de dados faltantes                                        | 2.2                |            |
| 13       | Métodos – Dados                | Protocolo de aquisição das imagens (fabricante, parâmetros)          | 2.2                |            |
| 14       | Métodos – Padrão de referência | Definição detalhada do padrão de referência                          | 2.3                |            |
| 15       | Métodos – Padrão de referência | Justificativa e limitações do padrão escolhido                       | 2.3                |            |
| 16       | Métodos – Padrão de referência | Quem anotou, quantos, qualificação                                   | 2.3                |            |
| 17       | Métodos – Padrão de referência | Como o conjunto de teste foi anotado                                 | 2.3                |            |
| 18       | Métodos – Padrão de referência | Variabilidade entre e intra-anotadores                               | 2.3 / 4.5          |            |
| 19       | Métodos – Partição             | Como os dados foram divididos (treino, ajuste, teste)                | 2.5                |            |
| 20       | Métodos – Partição             | Nível da divisão (paciente, imagem)                                  | 2.5                |            |
| 21       | Métodos – Teste                | Tamanho pretendido do conjunto de teste                              | 2.5                |            |
| 22       | Métodos – Modelo               | Descrição completa da arquitetura                                    | 2.6                |            |
| 23       | Métodos – Modelo               | Bibliotecas, versões e hardware                                      | 2.6                |            |
| 24       | Métodos – Modelo               | Inicialização dos parâmetros                                         | 2.6                |            |
| 25       | Métodos – Treinamento          | Aumento de dados, critério de parada, hiperparâmetros                | 2.7                |            |
| 26       | Métodos – Treinamento          | Escolha do modelo final                                              | 2.7                |            |
| 27       | Métodos – Treinamento          | Ensemble: componentes e combinação                                   | 2.7                |            |
| 28       | Métodos – Avaliação            | Métricas; comparação com modelos publicados                          | 2.8                |            |
| 29       | Métodos – Avaliação            | Incerteza (DP, IC) e testes estatísticos                             | 2.8                |            |
| 30       | Métodos – Avaliação            | Análise de robustez ou sensibilidade                                 | 2.8 / 3.5          |            |
| 31       | Métodos – Avaliação            | Métodos de explicabilidade e como foram validados                    | 2.8 / 3.5          |            |
| 32       | Métodos – Avaliação            | Avaliação em dados internos                                          | 2.8 / 3.2          |            |
| 33       | Métodos – Avaliação            | Teste em dados externos                                              | 2.8 / 3.3          |            |
| 34       | Métodos – Avaliação            | Registro de ensaio clínico                                           | NA                 |            |
| 35       | Resultados – Dados             | Casos incluídos e excluídos (fluxograma)                             | 3.1                |            |
| 36       | Resultados – Dados             | Características clínicas por partição                                | 3.1                |            |
| 37       | Resultados – Desempenho        | Desempenho do modelo final em todas as partições                     | 3.2, 3.3           |            |
| 38       | Resultados – Desempenho        | Estimativas com incerteza (IC 95%), ROC, subgrupos                   | 3.2, 3.3           |            |
| 39       | Resultados – Desempenho        | Análise de falhas (erros e exemplos)                                 | 3.4                |            |
| 40       | Discussão                      | Limitações (vieses, incerteza, generalização)                        | 4.5                |            |
| 41       | Discussão                      | Implicações práticas e uso pretendido                                | 4.4                |            |
| 42       | Outras informações             | Onde acessar o protocolo completo                                    | Inf. adicionais    |            |
| 43       | Outras informações             | Disponibilidade de código, modelos e dados                           | Inf. adicionais    |            |
| 44       | Outras informações             | Financiamento                                                        | Inf. adicionais    |            |

