# Tabela explicativa — Tarefa 1, itens a–f

Esta tabela acompanha o notebook `trabalho_1.ipynb`. O objetivo é explicar, em linguagem simples, **o que foi feito**, **quais comandos foram utilizados** e **por que cada comando foi escolhido**.

## 1. Visão geral

| Item | O que o enunciado pede | O que foi feito no notebook | Por que foi feito dessa forma | Resultado principal |
|---|---|---|---|---|
| **1a** | Organizar os dados usando Python | Os metadados dos dois bancos foram carregados e transformados em tabelas com nomes padronizados. Cada linha contém banco, caso, imagem, máscara, classe, BI-RADS e demais variáveis disponíveis. Os caminhos dos arquivos também foram criados e verificados. | Uma tabela por imagem facilita localizar os arquivos, analisar as variáveis e usar os dados futuramente nos modelos. A padronização permite trabalhar com os dois bancos usando a mesma lógica. | BUS-BRA: **1.875 registros**. Breast-Lesions-USG: **256 registros** antes da filtragem. |
| **1b** | Remover imagens sem tumor dos dois bancos | Foi criada a coluna `has_tumor`. Foram mantidas somente as classes `benign` e `malignant` que possuem máscara tumoral informada. A quantidade antes e depois foi exibida. | Casos normais sem lesão não pertencem ao objetivo binário benigno × maligno. Contar antes de remover deixa a exclusão transparente e reproduzível. | BUS-BRA: **1.875 → 1.875**. Breast-Lesions-USG: **256 → 252**, com remoção de **4 casos normais**. |
| **1c** | Avaliar as variáveis e sua relação com a saída esperada | Foram avaliados tipo, dados ausentes e quantidade de valores diferentes. Depois foram calculadas as proporções de malignidade por BI-RADS, equipamento, lado, forma e margem. Idade, largura e altura foram comparadas por classe usando boxplots. | Antes de modelar, é necessário saber quais variáveis existem, quais têm dados ausentes e quais apresentam relação aparente com malignidade. Isso também ajuda a encontrar variáveis que causariam vazamento do diagnóstico. | Foram auditadas **16 variáveis**. No Breast-Lesions-USG, os **41 valores ausentes de idade** foram identificados. BI-RADS `4a/4b/4c` foi corretamente harmonizado como categoria 4. |
| **1d** | Avaliar o balanceamento | Foram contados os casos benignos e malignos e calculados seus percentuais separadamente para cada banco. Foi criado um gráfico de barras. | A acurácia pode enganar quando uma classe é muito maior que a outra. Conhecer o balanceamento ajuda a escolher métricas e, se necessário, pesos de classe durante o treinamento. | BUS-BRA: **67,6% benignas** e **32,4% malignas**. Breast-Lesions-USG: **61,1% benignas** e **38,9% malignas**. |
| **1e** | Avaliar qualidade, resolução e artefatos | Cada imagem e máscara foi aberta e verificada. Foram avaliados resolução, divergência de dimensões, máscaras vazias, contraste, proporção ocupada pela lesão e integridade dos arquivos. Também foram criados histogramas e amostras visuais com a máscara sobreposta. | Verificar somente se o arquivo existe não garante que ele possa ser aberto ou que sua máscara esteja correta. Métricas automáticas encontram problemas objetivos; a amostra visual ajuda a observar textos, marcas e outros artefatos. | Foram auditados **2.127 pares imagem–máscara**. Não foram encontrados arquivos ausentes/corrompidos, máscaras vazias ou dimensões divergentes. Foram sinalizadas **41 imagens BUS-BRA com baixo contraste** pelo limiar heurístico adotado. |
| **1f** | Aplicar e avaliar pré-processamento, se necessário | Foram comparadas duas opções: **resize proporcional + padding 256×256** e **CLAHE + resize/padding**. O contraste foi medido pelo IQR e exemplos foram exibidos. A máscara não foi usada para recortar a imagem completa. | As redes precisam de dimensões fixas, mas forçar largura e altura deformaria a anatomia. O padding preserva a proporção. CLAHE foi tratado como experimento porque pode realçar contraste, mas também ruído. Não usar a máscara no recorte evita fornecer ao modelo uma informação manual indisponível no uso real. | Todas as **2.127 imagens** produziram saída 256×256. IQR mediano com CLAHE: **86,0 no BUS-BRA** e **73,5 no Breast-Lesions-USG**. CLAHE só deve ser adotado se melhorar a validação cruzada. |

## 2. Principais comandos e por que foram usados

### Item 1a — Organização dos dados

| Comando ou trecho | O que ele faz | Por que foi utilizado |
|---|---|---|
| `pd.read_csv(...)` | Lê o arquivo de metadados CSV do BUS-BRA e cria uma tabela do pandas. | O BUS-BRA fornece seus metadados em CSV. O pandas facilita filtrar, contar e analisar as colunas. |
| `pd.read_excel(...)` | Lê a planilha clínica do Breast-Lesions-USG. | Os metadados desse banco são fornecidos em XLSX. Esse comando é mais simples e seguro que ler manualmente o XML interno da planilha. |
| `pd.DataFrame({...})` | Cria uma nova tabela com as colunas selecionadas e padronizadas. | Permite dar os mesmos nomes às informações equivalentes dos dois bancos, como `case_id`, `image_id` e `target_malignant`. |
| `.astype("string").str.strip().str.lower()` | Converte textos para um formato uniforme, remove espaços e usa letras minúsculas. | Evita que valores equivalentes, como `Benign`, `benign` ou ` benign `, sejam tratados como categorias diferentes. |
| `Path(...) / "pasta" / arquivo` | Monta caminhos de arquivos de forma segura. | Funciona melhor que concatenar textos manualmente e deixa explícito onde cada imagem e máscara está localizada. |
| `.exists()` | Verifica se o arquivo existe no disco. | Confirma que o metadado realmente aponta para uma imagem ou máscara disponível. |
| `.map({"benign": 0, "malignant": 1})` | Converte a classe textual em alvo numérico. | Modelos binários e várias análises trabalham com 0 para benigno e 1 para maligno. |

**Como explicar:** “Primeiro transformei os metadados dos dois bancos em tabelas padronizadas, com uma linha por imagem e com os caminhos de imagem e máscara verificados.”

### Item 1b — Remoção dos casos sem tumor

| Comando ou trecho | O que ele faz | Por que foi utilizado |
|---|---|---|
| `classification.isin(["benign", "malignant"])` | Retorna verdadeiro somente para as duas classes do problema. | Exclui a classe `normal`, que não contém um tumor benigno ou maligno. |
| `mask_file.ne("")` | Verifica se o nome da máscara tumoral não está vazio. | Um caso só é considerado com tumor quando há uma máscara tumoral informada. |
| `df.loc[df["has_tumor"]].copy()` | Filtra a tabela e mantém somente os registros com tumor. | Produz o conjunto que será usado nas demais análises sem alterar a tabela original. |
| `len(original) - len(filtered_df)` | Calcula quantos registros foram removidos. | Documenta a remoção, em vez de simplesmente apagar casos sem informar a quantidade. |

**Como explicar:** “Criei uma regra explícita para identificar tumores e comparei as contagens antes e depois; somente quatro casos normais do banco externo foram removidos.”

### Item 1c — Variáveis e relação com malignidade

| Comando ou trecho | O que ele faz | Por que foi utilizado |
|---|---|---|
| `.isna().sum()` | Conta os valores ausentes de uma variável. | Mostra quais variáveis precisam de tratamento antes da modelagem. |
| `.nunique(dropna=True)` | Conta quantos valores diferentes existem. | Ajuda a entender se uma variável é binária, possui poucas categorias ou tem alta cardinalidade. |
| `.str.extract(r"([2-5])")` | Extrai a categoria principal do BI-RADS. | Harmoniza `4a`, `4b` e `4c` como categoria 4 sem perder o valor detalhado guardado em `birads_detail`. |
| `.groupby(feature)["target_malignant"]` | Agrupa os casos por uma variável. | Permite comparar a saída benigna/maligna dentro de cada categoria. |
| `.agg(n="size", malignos="sum", taxa_malignidade="mean")` | Calcula total, número de malignos e proporção maligna. | Como o alvo é 0/1, sua média corresponde diretamente à proporção de casos malignos. |
| `sns.boxplot(...)` | Compara a distribuição de uma variável numérica entre benignos e malignos. | Mostra mediana, dispersão e possíveis diferenças entre as classes sem depender apenas da média. |
| `ax.bar(...)` | Cria barras com a proporção de malignidade por categoria. | Facilita visualizar a relação entre variáveis categóricas e o alvo. |

**Como explicar:** “Avaliei dados ausentes e valores possíveis, depois comparei a proporção de malignidade nas categorias e a distribuição das variáveis numéricas entre as duas classes.”

**Cuidado metodológico:** `classification` não foi usada como variável explicativa porque ela própria forma o alvo. `histology`, `diagnosis`, `verification` e `interpretation` também foram evitadas nos gráficos preditivos porque podem conter o resultado diagnóstico e causar vazamento de informação.

### Item 1d — Balanceamento das classes

| Comando ou trecho | O que ele faz | Por que foi utilizado |
|---|---|---|
| `.value_counts()` | Conta quantas imagens pertencem a cada classe. | É a forma direta de medir o balanceamento. |
| `.reindex([0, 1], fill_value=0)` | Garante que benigno e maligno apareçam na ordem desejada. | Evita resultados incompletos caso uma classe não exista em algum subconjunto. |
| `100 * contagem / total` | Calcula o percentual de cada classe. | Percentuais são mais fáceis de comparar entre bancos de tamanhos diferentes. |
| `sns.barplot(...)` | Cria o gráfico de barras por banco e classe. | Torna o desbalanceamento mais fácil de perceber visualmente. |

**Como explicar:** “Contei benignos e malignos separadamente em cada banco, porque juntar os bancos esconderia suas distribuições originais.”

### Item 1e — Qualidade das imagens

| Comando ou trecho | O que ele faz | Por que foi utilizado |
|---|---|---|
| `Image.open(path)` | Tenta abrir o arquivo da imagem. | Um arquivo pode existir, mas estar corrompido ou ilegível. A abertura confirma sua integridade básica. |
| `.convert("L")` | Converte a imagem para escala de cinza. | Ultrassons são analisados pela intensidade, e um único canal simplifica as métricas e o modelo. |
| `np.asarray(..., dtype=np.uint8)` | Transforma a imagem em uma matriz de pixels entre 0 e 255. | Permite calcular dimensões, percentis e aplicar operações do OpenCV. |
| `image.shape` | Retorna altura e largura da imagem. | Permite avaliar as resoluções e comparar as dimensões com a máscara. |
| `mask.shape != image.shape` | Detecta dimensões incompatíveis. | Imagem e máscara precisam estar alinhadas pixel a pixel. |
| `mask > 127` | Converte a máscara em valores booleanos, fundo ou lesão. | Evita depender de pequenas variações nos valores do PNG e possibilita calcular a área da lesão. |
| `binary.mean()` | Calcula a fração da imagem ocupada pela máscara. | Como valores verdadeiros valem 1, a média corresponde à proporção de pixels da lesão. |
| `np.percentile(image, [5, 25, 75, 95])` | Calcula percentis de intensidade. | Permite medir contraste de forma menos sensível a poucos pixels extremos. |
| `(q3 - q1) < 25` | Sinaliza imagens de baixo contraste usando IQR. | É um limiar heurístico para orientar a inspeção, não uma regra para excluir automaticamente imagens. |
| `sns.scatterplot(...)` e `sns.histplot(...)` | Mostram resoluções e distribuições de contraste/tamanho da lesão. | Facilitam encontrar padrões, grupos e valores incomuns. |
| `ax.imshow(...)` | Exibe imagens e máscaras sobrepostas. | A inspeção visual identifica textos, marcas e artefatos que métricas simples podem não detectar. |

**Como explicar:** “Verifiquei automaticamente a integridade, resolução, contraste e alinhamento das máscaras e complementei isso com inspeção visual.”

### Item 1f — Pré-processamento

| Comando ou trecho | O que ele faz | Por que foi utilizado |
|---|---|---|
| `scale = 256 / max(h, w)` | Calcula uma única escala para altura e largura. | Mantém a proporção original e evita deformar a imagem. |
| `cv2.resize(...)` | Redimensiona a imagem para as novas dimensões proporcionais. | Redes neurais exigem dimensões consistentes entre as imagens. |
| `cv2.INTER_AREA` | Interpolação usada quando a imagem é reduzida. | É apropriada para redução e tende a produzir menos artefatos. |
| `cv2.INTER_LINEAR` | Interpolação usada quando a imagem precisa ser ampliada. | É uma escolha simples e adequada para ampliação. |
| `np.zeros((256, 256), dtype=np.uint8)` | Cria um quadro preto de 256×256. | O espaço não ocupado pela imagem redimensionada precisa ser preenchido para gerar dimensões fixas. |
| `canvas[top:top+new_h, left:left+new_w] = resized` | Centraliza a imagem redimensionada no quadro. | Produz padding distribuído ao redor da imagem, sem esticá-la. |
| `cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))` | Cria o realce de contraste local CLAHE. | Avalia se destacar diferenças locais de intensidade pode beneficiar as imagens de ultrassom. O limite evita realce ilimitado do ruído. |
| `.apply(image)` | Aplica CLAHE à imagem. | Gera a variante que será comparada ao baseline. |
| `np.percentile(image, [25, 75])` e `q3 - q1` | Calculam o IQR do contraste. | Permitem comparar quantitativamente o contraste antes e depois. |
| `baseline.shape == (256, 256)` | Verifica a dimensão final. | Confirma automaticamente que o pré-processamento funcionou em todas as imagens. |
| `preprocessing.melt(...)` | Reorganiza as métricas antes/depois em formato longo. | Esse formato é adequado para construir o boxplot comparativo. |
| `imagem.astype("float32") / 255.0` | Converte pixels para o intervalo `[0,1]` durante o treinamento. | A normalização melhora a escala numérica fornecida à rede e não exige salvar outra cópia dos PNGs. |

**Como explicar:** “Padronizei as dimensões sem deformar as imagens e comparei um baseline simples com CLAHE; a escolha definitiva será feita pela validação cruzada, não apenas pelo aumento de contraste.”

#### Por que “Original” e “Resize/pad” parecem praticamente iguais?

Sim, essa semelhança é esperada e representa um resultado positivo. O `resize/pad` não foi criado para alterar o conteúdo clínico nem o contraste da imagem. Sua função é somente padronizar as dimensões para 256 × 256 pixels, mantendo a proporção original.

| O que se observa | Explicação |
|---|---|
| A imagem original e a imagem com `resize/pad` parecem quase iguais. | O conteúdo e as proporções foram deliberadamente preservados. O objetivo não é mudar a aparência da lesão. |
| As duas imagens parecem ocupar o mesmo tamanho na figura. | O comando `imshow()` ajusta automaticamente cada matriz ao tamanho do painel. Portanto, uma imagem original de, por exemplo, 274 × 353 e uma imagem processada de 256 × 256 são exibidas em painéis visualmente iguais. |
| O padding preto é pouco perceptível. | As imagens de ultrassom já possuem áreas e bordas escuras. O preenchimento preto pode se misturar com o fundo existente. |
| A versão com CLAHE parece mais diferente. | O CLAHE altera o contraste local. Já o `resize/pad` altera principalmente dimensão e enquadramento, não as intensidades clínicas da imagem. |

O que mudou de fato:

```text
Original: dimensões variáveis, por exemplo 274 × 353 pixels
Resize/pad: dimensões fixas de 256 × 256 pixels
CLAHE + resize/pad: dimensões fixas de 256 × 256 e contraste local realçado
```

Na apresentação, os títulos das figuras podem incluir as dimensões para deixar a diferença evidente:

```text
Original — 274 × 353
Resize/pad — 256 × 256
CLAHE + resize/pad — 256 × 256
```

**Frase sugerida para explicar:** “As imagens original e resize/pad parecem semelhantes porque esse processamento deve preservar o conteúdo anatômico; a mudança está na padronização para 256 × 256, enquanto o CLAHE também modifica o contraste.”

## 3. Ordem lógica do trabalho

```text
Metadados dos bancos
        ↓
1a. Organizar e padronizar
        ↓
1b. Remover casos sem tumor
        ↓
1c. Conhecer variáveis e relações com malignidade
        ↓
1d. Medir o balanceamento
        ↓
1e. Verificar integridade e qualidade visual
        ↓
1f. Padronizar dimensões e comparar CLAHE
        ↓
Dados preparados para a futura modelagem
```

## 4. Resumo curto para apresentação

| Item | Frase curta para falar |
|---|---|
| **1a** | “Organizei os dois bancos em tabelas padronizadas e validei os caminhos das imagens e máscaras.” |
| **1b** | “Removi somente quatro casos normais do banco externo; todos os 1.875 registros do BUS-BRA já tinham tumor.” |
| **1c** | “Analisei disponibilidade, dados ausentes e relação das variáveis com malignidade, evitando informações que vazam o diagnóstico.” |
| **1d** | “Os dois bancos têm predominância benigna, mas ambas as classes possuem número suficiente de exemplos.” |
| **1e** | “Auditei 2.127 pares imagem–máscara; não encontrei arquivos inválidos, mas 41 imagens BUS-BRA foram sinalizadas por baixo contraste.” |
| **1f** | “Padronizei as imagens em 256×256 sem deformação e comparei o baseline com CLAHE, que será aceito apenas se melhorar a validação cruzada.” |

## 5. Interpretação final

O notebook não tenta provar que uma transformação é melhor apenas porque altera visualmente as imagens. O processamento básico de **resize proporcional + padding** é necessário para produzir entradas com o mesmo tamanho. Já o **CLAHE é opcional** e deve ser comparado de maneira controlada durante a modelagem.

Da mesma forma, os alertas de qualidade não excluem imagens automaticamente. Eles indicam casos que merecem inspeção. Isso preserva os dados e evita decisões baseadas somente em limiares heurísticos.
