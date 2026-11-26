"""Natural-language understanding: user message -> structured JSON.

Primary path : LLM with the extraction prompt (V1 or V2) in JSON mode.
Fallback path: a small rule-based parser, used ONLY when the LLM call fails or
returns invalid JSON. The UI tells the user clearly when the fallback is used.
"""
from __future__ import annotations

import json
import re

from categories import CATEGORIES
from llm_client import BaseLLM, LLMError
from prompts import EXTRACTION_BUILDERS
from text_utils import normalize_digits


def parse_json(text: str) -> dict | None:
    """Robustly pull the first JSON object out of a model response."""
    if not text:
        return None
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.MULTILINE).strip()
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            try:
                obj = json.loads(match.group())
                return obj if isinstance(obj, dict) else None
            except json.JSONDecodeError:
                return None
    return None


def llm_extract(llm: BaseLLM, message: str, state_summary: dict, last_question: str,
                version: str = "v2") -> tuple[dict, str]:
    """Return (raw_json, raw_text). Raises LLMError on failure / invalid JSON."""
    system, user = EXTRACTION_BUILDERS[version](message, state_summary, last_question)
    text = llm.chat(system, user, json_mode=True, temperature=0.0)
    data = parse_json(text)
    if data is None:
        raise LLMError(f"Model did not return valid JSON: {text[:120]!r}")
    return data, text


# ---------------------------------------------------------------------------
# Rule-based fallback parser (no LLM). Deliberately simple.
# ---------------------------------------------------------------------------
NUM_RE = re.compile(
    r"(-?\d+(?:[.,]\d+)*)\s*(k|K|ألف|الف|آلاف|الاف|ألاف|thousand|مليون|million)?"
    r"|(ألفين|الفين|ألف|الف)"
)
INCOME_KW = ["راتب", "دخل", "مكافأة", "مكافاة", "أقبض", "اقبض", "salary", "income", "earn", "paid", "make"]
GOAL_KW = ["أوفر", "اوفر", "أجمع", "اجمع", "ادخر", "أدخر", "هدف", "توفير", "save", "saving", "goal", "buy", "أشتري", "اشتري", "شراء"]
MONTH_KW = ["شهر", "أشهر", "اشهر", "شهور", "month", "months"]
YEAR_KW = ["سنة", "سنه", "سنوات", "year", "years"]
SAVED_KW = ["عندي", "موفر", "موفرة", "جاهز", "already", "saved so far", "have saved"]
CONFIRM_KW = ["نعم", "ايوه", "أيوه", "ايوا", "تمام", "صح", "اعتمد", "أكد", "اكد", "موافق", "yes", "correct", "confirm", "ok", "okay", "yep", "sure"]
DENY_KW = ["لا", "غلط", "no", "wrong", "nope"]
RESTART_KW = ["ابدأ من جديد", "من جديد", "restart", "start over", "reset"]
GREET_KW = ["مرحبا", "السلام", "هلا", "hello", "hi", "hey"]


def _amount(num_str, unit, word):
    if word:
        return 2000.0 if word in ("ألفين", "الفين") else 1000.0
    value = float(num_str.replace(",", ""))
    if unit:
        unit = unit.lower()
        if unit in ("k", "ألف", "الف", "آلاف", "الاف", "ألاف", "thousand"):
            value *= 1000
        elif unit in ("مليون", "million"):
            value *= 1_000_000
    return value


def _has(text: str, words) -> bool:
    return any(re.search(rf"(^|\W){re.escape(w)}", text) for w in words)


def rule_extract(message: str, last_slot: str | None = None) -> dict:
    text = normalize_digits(message).lower()
    out = {"intent": "provide_info", "income": None, "currency": None, "expenses": {},
           "remove_expenses": [], "goal_name": None, "goal_amount": None,
           "goal_months": None, "current_savings": None, "unclear": []}

    if _has(text, RESTART_KW):
        out["intent"] = "restart"
        return out

    clauses = re.split(r"[،;\n]|,(?!\d{3})|\.(?!\d)|\s+و(?=\S)|\s+and\s+|\s+و\s+", text)
    found_any = False
    for clause in clauses:
        if not clause.strip():
            continue
        matches = list(NUM_RE.finditer(clause))
        months_only = _has(clause, YEAR_KW) and not matches
        if months_only:  # "خلال سنة"
            out["goal_months"] = 12
            found_any = True
            continue
        for m in matches:
            num_str, unit, word = m.group(1), m.group(2), m.group(3)
            value = _amount(num_str, unit, word) if (num_str or word) else None
            if value is None:
                continue
            found_any = True
            after = clause[m.end(): m.end() + 12]
            dur = re.match(r"\s*(months?|years?|شهر|أشهر|اشهر|شهور|سنة|سنه|سنوات)", after)
            if dur:
                months = value * (12 if dur.group(1) in ("year", "years", "سنة", "سنه", "سنوات") else 1)
                out["goal_months"] = months
                continue
            cat = None
            for key, c in CATEGORIES.items():
                if _has(clause, [k.lower() for k in c["keywords"]]):
                    cat = key
                    break
            if _has(clause, INCOME_KW):
                out["income"] = value
            elif _has(clause, SAVED_KW) and out["goal_amount"] is not None:
                out["current_savings"] = value
            elif _has(clause, GOAL_KW):
                out["goal_amount"] = value
            elif cat:
                out["expenses"][cat] = value
            elif last_slot == "income":
                out["income"] = value
            elif last_slot == "goal_amount":
                out["goal_amount"] = value
            elif last_slot == "goal_months":
                out["goal_months"] = value
            elif last_slot == "expenses":
                out["expenses"]["other"] = value

    if not found_any:
        if _has(text, CONFIRM_KW):
            out["intent"] = "confirm"
        elif _has(text, DENY_KW):
            out["intent"] = "deny"
        elif _has(text, GREET_KW):
            out["intent"] = "greeting"
        else:
            out["intent"] = "question"
    return out
