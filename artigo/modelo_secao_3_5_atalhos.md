# Versão modelo — 3.5 O modelo acerta pelo motivo certo? (com Figura 8)

> 06/12/2026. Atende ao **item 5 do enunciado** (IA explicável) e às **anotações 2 e 3 da professora**
> (Toshiba; Pista 2 nos dados de teste). Métodos correspondentes: Seção 2.8, §5 a §10.
>
> Fontes (nada foi retreinado):
> - Pista 1: saída de `grad_cam.py` (rodado de novo em 06/12; mesmos números da apresentação).
> - Pista 2: `resultados/experimento_apagar_lesao_ic_pareado.csv` (**novo**, BUS-BRA, IC por paciente,
>   gerado por `scripts/ic_pista2_busbra.py`) e `experimento_apagar_lesao_breast.csv` /
>   `_breast_diferencas.csv` (teste externo).
> - Pista 3: `resultados/experimento_3f_forma_textura_ic_paciente.csv` (**novo**, BUS-BRA, IC por
>   paciente, `scripts/ic_pista3_busbra.py`) e `experimento_3f_forma_textura_ic.csv` (teste externo).
> - Aparelho: `resultados/analise_toshiba.csv` e a saída de `analise_toshiba.py` (rodado de novo em
>   06/12; CSV idêntico ao de 22/11).
> - Figura: `scripts/figura8_atalhos.py` → `resultados/graficos/fig8_atalhos.png` (300 dpi).
>
> **Todos os números são de teste**: fold de teste no BUS-BRA (a Pista 1 só no fold 1) e teste externo.
>
> **A Pista 4 (máscara) não está aqui:** ela vai para a 3.6, porque pergunta outra coisa (quanto o 3f
> depende da máscara manual), e não se o modelo usa um atalho.

---

## 3.5 O modelo acerta pelo motivo certo?

**[§1 — Pista 1: Grad-CAM]**
No fold 1 do BUS-BRA (376 imagens de teste), a fração do mapa Grad-CAM do 3a que caiu dentro da lesão foi,
em média, de 8,2% (mediana de 5,0%), igual à fração da imagem ocupada pela lesão (8,2%), que é o valor
esperado se a ativação estivesse espalhada ao acaso (Figura 8A). No 3f, que recebe o recorte da lesão, a
fração foi de 68,2%, próxima à área da lesão dentro do recorte (66,6%).

**[§2 — Pista 2: apagar a lesão no 3a]**
No BUS-BRA, apagar a lesão reduziu a AUC agrupada do 3a de 0,772 (IC 95% 0,745 a 0,799) para 0,743 (0,714
a 0,771), uma queda de 0,029 (0,015 a 0,044). Apagar uma região de controle, de mesmo tamanho e formato,
longe da lesão, reduziu a AUC para 0,749 (0,720 a 0,777), e o IC 95% da diferença entre as duas versões incluiu o zero (+0,006; −0,013 a +0,025). Com só a lesão visível, a AUC caiu para 0,555 (0,518 a 0,591). No
teste externo, o padrão se repetiu (Figura 8B): AUC de 0,668 na imagem original, 0,650 sem a lesão, 0,652
com o controle e 0,496 só com a lesão, com diferença entre controle e lesão apagada de +0,001 (−0,033 a
+0,033).

**[§3 — Pista 3: forma ou textura no 3f]**
No BUS-BRA, retirar a textura interna da lesão não alterou a AUC do 3f (+0,001; IC 95% −0,007 a +0,010),
retirar o tecido em volta reduziu-a em 0,034 (−0,047 a −0,022), e a silhueta sozinha, que conserva apenas a forma dada pela máscara, manteve AUC de 0,908 (0,891 a
0,925), 0,014 abaixo da original (−0,026 a −0,001) (Figura 8C). No teste externo, as três
alterações reduziram a AUC: −0,035 sem a textura (−0,061 a −0,010), −0,023 sem o contexto (−0,048 a
−0,002) e −0,045 só com a forma (−0,079 a −0,012), que ainda manteve AUC de 0,822 (0,765 a 0,873).

**[§4 — Aparelho Toshiba]**
No BUS-BRA, o 3a classificou como malignas 38% das 71 lesões benignas adquiridas no aparelho Toshiba (IC
95% 28 a 50%), contra 18% das 1.183 benignas dos aparelhos GE (16 a 20%) (Figura 8D). Como as benignas do
Toshiba tinham mais BI-RADS 4 ou 5 (62% contra 20%), calculamos a taxa esperada se o Toshiba tivesse, em
cada categoria BI-RADS, a mesma taxa do GE: 25%. A mistura de categorias explicou, assim, 34% da
diferença. Dentro da mesma categoria, o Toshiba manteve taxas maiores, sem significância estatística
(BI-RADS 3: 33% contra 18%, p = 0,083; BI-RADS 4: 40% contra 29%, p = 0,149; teste exato de Fisher). As
64 ativações da penúltima camada do 3a distinguiram Toshiba de GE com AUC de 0,83 (0,84 só entre as
benignas). Sem a lesão, o 3a continuou chamando de malignas 41% das benignas do Toshiba (32% no GE). No 3f,
a taxa de falsos positivos foi de 8% nos dois aparelhos (Toshiba 4 a 17%; GE 7 a 10%).

---

### Figura 8 — legenda sugerida

**Figura 8.** O modelo acerta pelo motivo certo? (A) Fração do mapa Grad-CAM dentro da lesão (ponto cheio)
comparada à fração da área ocupada pela lesão, que é o esperado ao acaso (ponto vazio), no fold 1 do
BUS-BRA. (B) AUC do 3a com a imagem original, com uma região de controle apagada, sem a lesão e só com a
lesão. (C) AUC do 3f com a imagem original, sem a textura interna da lesão, sem o tecido em volta e só com
a silhueta. Em B e C, azul = BUS-BRA (validação cruzada; IC por *bootstrap* por paciente) e laranja =
Breast-Lesions-USG (teste externo, média dos cinco modelos de fold); a linha pontilhada marca AUC de 0,5.
(D) Taxa de falsos positivos nas lesões benignas dos aparelhos GE e Toshiba no BUS-BRA, com IC 95% de
Wilson; o traço horizontal marca a taxa esperada no Toshiba só pela sua mistura de categorias BI-RADS. Os
modelos não foram retreinados: cada imagem alterada foi classificada pelo modelo do fold em que estava no
teste.

Arquivo: `resultados/graficos/fig8_atalhos.png`

Os exemplos visuais (mapas Grad-CAM e as versões de cada pista) ficam no apêndice:
`gradcam_3a_3f.png`, `apagar_lesao_breast_exemplo.png`, `forma_textura_exemplo_3f.png`.

---

## Por que assim

1. **Uma pista por parágrafo, sempre na mesma ordem:** o que foi feito → o número → o controle. Os
   quatro painéis da figura seguem a mesma ordem do texto.
2. **A Pista 2 agora tem IC também no BUS-BRA.** Antes só havia média ± DP dos folds no BUS-BRA, e o IC
   estava só no Breast. Para comparar os dois bancos com a mesma régua, calculei o IC pareado por
   paciente (script novo, sem retreinar). O resultado confirma o que você apresentou: **apagar a lesão
   pesa o mesmo que apagar outro lugar**, nos dois bancos.
3. **O controle é o centro da Pista 2.** Sem ele, a queda de 0,029 seria lida como "o 3a usa a lesão".
   Com ele, vê-se que qualquer mancha no lugar errado derruba quase o mesmo tanto. Por isso o texto dá a
   diferença controle − sem lesão, e não só a queda.
4. **"Sem significância" e não "o Toshiba não erra mais".** Os p de 0,083 e 0,149 vêm de grupos pequenos
   (21 e 42 benignas Toshiba). Não diga que não há efeito: diga que o estudo não teve tamanho para
   mostrá-lo.
5. **Os fatos ficam aqui; a leitura vai para a 4.3.** "O 3a usa atalhos", "o 3f decide pela forma" e "o
   recorte remove o atalho do aparelho" são interpretações. Aqui só há números.

## O que vai para a Discussão (4.3)

- **Grad-CAM é a pista mais fraca, e o próprio dado mostra isso.** No 3a, o calor dentro da lesão é igual
  ao acaso (8,2% × 8,2%): o modelo não olha especialmente para a lesão. No 3f, 68% contra 67% também é
  quase o acaso, mas aí a lesão já ocupa dois terços do recorte, então o Grad-CAM não consegue separar
  "olhou a lesão" de "olhou o recorte". É exatamente por isso que as Pistas 2 e 3, que **mexem na
  imagem**, são necessárias.
- **Pista 2:** o 3a se apoia no conjunto da imagem, e não na lesão: tirar a lesão ou tirar outra região
  dá no mesmo, e a lesão sozinha não basta (0,555; 0,496 no externo, que é o acaso).
- **Pista 3:** no BUS-BRA, a forma sustenta quase toda a decisão do 3f; no teste externo, a textura passa
  a contar. Ligação com o BI-RADS: forma, orientação e margem são descritores do léxico.
- **Aparelho:** um terço do excesso de falsos positivos do Toshiba vem de casos mais difíceis
  (confundimento); o restante, junto com a sondagem (AUC 0,83) e a persistência sem a lesão, é
  compatível com um atalho de aparelho. No 3f, a taxa geral se igualou.

## ⚠ Para conferir antes de usar

- **3f no Toshiba, por BI-RADS:** a taxa geral é igual (8% × 8%), mas, dentro das categorias, o Toshiba
  tem mais falsos positivos no BI-RADS 2 (1 de 6 = 17% contra 2%) e no 3 (3 de 21 = 14% contra 4%), e
  menos no 4 (5% contra 29%). Com n tão pequeno isso não é conclusivo, mas **não escreva "o 3f elimina o
  efeito do aparelho"**. Escreva "a taxa geral de falsos positivos se igualou". O `levantamento_literatura.md`
  (tabela de diferenciais) ainda tem a frase forte "elimina a diferença": não a copie de lá.
- **O IC do 3f original no Breast** saiu 0,817–0,911 no `experimento_3f_forma_textura_ic.csv` e
  0,819–0,911 no `ic_paciente.csv` (sorteios diferentes, mesma semente). A AUC é a mesma (0,867). Na
  Tabela 4 vale o do `ic_paciente.csv`; aqui o texto só usa as **diferenças**, que vêm do mesmo sorteio.
- **A Pista 1 é só do fold 1 e não tem IC.** Diga isso na legenda (já está) e não compare 3a × 3f com
  teste estatístico.
- **"Decisões que mudaram"** (16,2% sem a lesão × 9,5% com o controle no BUS-BRA; 11,1% × 4,4% no
  externo) não entrou no texto. Esse dado sugere que apagar a lesão muda **mais decisões** que o controle,
  embora a AUC caia igual. Se quiser usar, é uma frase na Discussão, com cuidado: limiar 0,5, sem IC.
- **Anotação 3 ("avaliar nos dados de teste"):** o §2 responde a ela nos dois sentidos possíveis. No
  BUS-BRA, cada imagem foi avaliada pelo modelo do fold em que estava no teste; no Breast, é o teste
  externo.
