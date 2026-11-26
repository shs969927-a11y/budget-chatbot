"""Loads the expense-category definitions from data/expense_categories.json."""
import json

import config

with open(config.DATA_DIR / "expense_categories.json", encoding="utf-8") as fh:
    CATEGORIES: dict = json.load(fh)["categories"]

CATEGORY_KEYS = list(CATEGORIES.keys())


def label(key: str, lang: str) -> str:
    cat = CATEGORIES.get(key)
    if not cat:
        return key
    return cat["label_ar"] if lang == "ar" else cat["label_en"]


def normalize_category(raw: str) -> str | None:
    """Map a category name returned by the LLM (or a user word) to a canonical key."""
    if not raw:
        return None
    text = str(raw).strip().lower()
    if text in CATEGORIES:
        return text
    for key, cat in CATEGORIES.items():
        if text == cat["label_en"].lower() or text == cat["label_ar"]:
            return key
        for kw in cat["keywords"]:
            if kw.lower() == text or kw.lower() in text:
                return key
    return None
