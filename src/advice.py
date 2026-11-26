"""LLM-generated advice + a grounding check that rejects invented numbers."""
from __future__ import annotations

import re

from budget_engine import allowed_numbers
from llm_client import BaseLLM, LLMError
from nlg import template_advice
from prompts import ADVICE_BUILDERS
from text_utils import normalize_digits


def find_ungrounded_numbers(text: str, plan: dict) -> list[float]:
    """Return numbers (>= 10) in the advice text that do not appear in the plan."""
    allowed = allowed_numbers(plan)
    allowed_ints = {round(x) for x in allowed}
    found = []
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", normalize_digits(text)):
        raw = m.group().replace(",", "")
        try:
            value = float(raw)
        except ValueError:
            continue
        if value < 10:
            continue  # list numbering, small counts
        if round(value, 1) in allowed or round(value) in allowed_ints:
            continue
        found.append(value)
    return found


def wrong_language_words(text: str, lang: str) -> list[str]:
    """For Arabic advice, return Latin-script words (except currency codes) - small models
    sometimes mix English into Arabic output."""
    if lang != "ar":
        return []
    words = re.findall(r"[A-Za-z]{2,}", text)
    return [w for w in words if w.upper() not in {"SAR", "USD", "EUR", "AED", "KWD", "QAR", "BHD", "OMR", "EGP"}]


def generate_advice(llm: BaseLLM, plan: dict, lang: str, version: str = "v2") -> dict:
    """Return {'text', 'source', 'ungrounded', 'error'}; never raises."""
    system, user = ADVICE_BUILDERS[version](plan, lang)
    extra = ""
    bad: list[float] = []
    foreign: list[str] = []
    for attempt in range(2):
        try:
            text = llm.chat(system, user + extra, temperature=0.3).strip()
        except LLMError as exc:
            return {"text": template_advice(plan, lang), "source": "template", "ungrounded": [],
                    "wrong_language": [], "error": str(exc)}
        bad = find_ungrounded_numbers(text, plan)
        foreign = wrong_language_words(text, lang)
        leaked = any(tok in text for tok in ("<", ">", "PLAN JSON", "Line 1", "feasible\""))
        if leaked:
            foreign = foreign + ["<format-leak>"] * 2
        if not bad and len(foreign) <= 1:
            return {"text": text, "source": "llm", "ungrounded": [], "wrong_language": [], "error": None}
        # build a corrective instruction for the single retry
        extra = "\n\nYour previous answer was rejected by the application:"
        if bad:
            extra += f" it used numbers that are NOT in the plan {bad};"
        if len(foreign) > 1:
            extra += (f" it contained English words or copied format text {foreign[:5]}; write only the"
                      " final advice, fully in the requested language;")
        extra += " rewrite it following all constraints."
    # LLM kept failing the checks -> safe template fallback
    return {"text": template_advice(plan, lang), "source": "template_after_check_failure",
            "ungrounded": bad, "wrong_language": foreign, "error": None}
