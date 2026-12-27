from io import BytesIO
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = {"lang_1_word", "lang_2_word", "tag"}


def parse_vocabulary_file(filename: str, content: bytes) -> list[dict[str, Any]]:
    """Lit un fichier .xlsx ou .csv et retourne une liste de mots nettoyés."""
    lower_name = filename.lower()

    if lower_name.endswith(".csv"):
        df = pd.read_csv(BytesIO(content))
    elif lower_name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(BytesIO(content), engine="openpyxl")
    else:
        raise ValueError("Format non supporté. Utilise un fichier .csv ou .xlsx.")

    # Normalise les noms de colonnes (minuscules, sans espaces autour)
    df.columns = [str(col).strip().lower() for col in df.columns]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes : {', '.join(sorted(missing))}")

    # Remplace les NaN (cellules vides) par None
    df = df.where(pd.notnull(df), None)

    parsed_rows: list[dict[str, Any]] = []
    for index, row in df.iterrows():
        line_number = index + 2  # +2 car ligne 1 = en-tête dans Excel

        en_word = str(row["lang_1_word"]).strip() if row["lang_1_word"] is not None else ""
        raw_translations = str(row["lang_2_word"]).strip() if row["lang_2_word"] is not None else ""
        tag = str(row["tag"]).strip() if row["tag"] is not None else ""

        if not en_word or not raw_translations or not tag:
            continue  # ignore les lignes incomplètes

        translations = [t.strip() for t in raw_translations.split(";") if t.strip()]
        if not translations:
            continue

        detail = str(row["detail"]).strip() if "detail" in df.columns and row["detail"] is not None else None

        raw_level = row["level"] if "level" in df.columns else None
        try:
            level = int(raw_level) if raw_level is not None else 1
            level = max(1, min(6, level))
        except (ValueError, TypeError):
            level = 1

        parsed_rows.append(
            {
                "line": line_number,
                "lang_1_word": en_word,
                "lang_2_word": translations,
                "tag": tag,
                "detail": detail,
                "level": level,
            }
        )

    return parsed_rows