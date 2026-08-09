from __future__ import annotations

# Utilitários compartilhados de limpeza de texto e construção do alvo binário.
# Usados pelos scripts de organização (1a, 1b) para padronizar campos livres e
# converter a classificação histopatológica em target_malignant (0 benigno, 1 maligno).

NULL_TEXT_VALUES = {
    # Variantes textuals comuns que devem ser tratadas como ausência de dado.
    "nan",
    "na",
    "none",
    "null",
    "not available",
}


def clean_text(value: str | None) -> str:
    """Normaliza um texto de entrada.

    Passo a passo:
      1. Se o valor for nulo, retorna string vazia.
      2. Converte para string e remove espaços nas bordas.
      3. Compara com a lista NULL_TEXT_VALUES (ignorando maiúsculas);
         se bater, substitui por "" (ausência de dado).
      4. Retorna o texto limpo.
    """
    if value is None:
        return ""

    text = str(value).strip()
    if text.lower() in NULL_TEXT_VALUES:
        return ""
    return text


def normalize_number_text(value: str | None) -> str:
    """Converte números que chegaram como texto em formato canônico.

    Exemplo: "3.0" vira "3"; "4a" continua "4a".
    Passo a passo:
      1. Limpa o texto com clean_text.
      2. Tenta converter para float; se falhar, retorna o texto original.
      3. Se for inteiro, converte para int (ex: "2.0" -> "2").
      4. Caso contrário, mantém o texto original.
    """
    text = clean_text(value)
    if not text:
        return ""

    try:
        number = float(text)
    except ValueError:
        return text

    if number.is_integer():
        return str(int(number))
    return text


def target_from_classification(classification: str) -> str:
    """Converte a classificação do dataset no alvo binário (string "0" ou "1").

    Regra:
      - "malignant" (case-insensitive) -> "1" (maligno)
      - "benign" (case-insensitive) -> "0" (benigno)
      - qualquer outro valor -> levanta ValueError
    """
    normalized = clean_text(classification).lower()

    if normalized == "malignant":
        return "1"
    if normalized == "benign":
        return "0"

    raise ValueError(f"Classificacao desconhecida para target_malignant: {classification!r}")
