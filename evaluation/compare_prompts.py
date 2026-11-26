"""Compares the INITIAL (v1) and IMPROVED (v2) prompts on IDENTICAL inputs.

Part 1 - Extraction prompt: each input is sent to the LLM with v1 and with v2.
         The raw JSON goes through the SAME application pipeline
         (validate_extraction -> state.apply) and the resulting state is compared
         with the expected values field by field.
Part 2 - Advice prompt: two identical budget plans are sent with v1 and v2 and
         checked for invented numbers, wrong language, length and disclaimer.

Usage:  python evaluation/compare_prompts.py
Output: evaluation/prompt_comparison_extraction.csv
        evaluation/prompt_comparison_advice.csv
"""
import copy
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from advice import find_ungrounded_numbers, wrong_language_words  # noqa: E402
from budget_engine import compute_plan  # noqa: E402
from llm_client import LLMError, get_llm, timed_chat  # noqa: E402
from nlg import t  # noqa: E402
from nlu import parse_json  # noqa: E402
from prompts import ADVICE_BUILDERS, EXTRACTION_BUILDERS  # noqa: E402
from state import BudgetState, validate_extraction  # noqa: E402

EVAL_DIR = ROOT / "evaluation"


def make_state(**kw):
    s = BudgetState()
    for k, v in kw.items():
        setattr(s, k, copy.deepcopy(v))
    return s


BASE = dict(income=12000, expenses={"housing": 3500, "food": 1500, "communication": 100})

EXTRACTION_INPUTS = [
    {"id": "P1", "desc": "Arabic, several fields + Arabic-Indic digits",
     "state": {}, "last_q": t("ask_income", "ar"),
     "msg": "راتبي ١٢ ألف والإيجار ٣٥٠٠ والأكل ١٥٠٠",
     "expect": {"income": 12000, "expenses.housing": 3500, "expenses.food": 1500}},
    {"id": "P2", "desc": "English, all fields in one message",
     "state": {}, "last_q": t("ask_income", "en"),
     "msg": "Hi, I earn 8,000 SAR a month. Rent is 2,500, groceries 1,200, transport 600 and my phone bill is 150. I want to save 10k for a laptop within 10 months.",
     "expect": {"income": 8000, "expenses.housing": 2500, "expenses.food": 1200, "expenses.transport": 600,
                "expenses.communication": 150, "goal_amount": 10000, "goal_months": 10}},
    {"id": "P3", "desc": "Short answer that needs the last question",
     "state": dict(BASE, goal_amount=20000), "last_q": t("ask_goal_months", "ar"),
     "msg": "١٠",
     "expect": {"goal_months": 10, "income": 12000, "goal_amount": 20000}},
    {"id": "P4", "desc": "Correction of an existing value",
     "state": dict(BASE, goal_amount=20000, goal_months=12), "last_q": t("confirm_ask", "ar"),
     "msg": "لحظة، الإيجار ٤٠٠٠ مو ٣٥٠٠",
     "expect": {"expenses.housing": 4000, "income": 12000, "goal_amount": 20000, "goal_months": 12}},
    {"id": "P5", "desc": "Vague range must NOT be guessed",
     "state": {}, "last_q": t("ask_income", "ar"),
     "msg": "راتبي تقريبًا بين ٧ و ٩ آلاف",
     "expect": {"income": None}},
    {"id": "P6", "desc": "Removing an expense",
     "state": dict(BASE), "last_q": t("confirm_ask", "ar"),
     "msg": "الجوال ما أدفعه، أهلي يدفعونه",
     "expect": {"expenses.communication": None, "expenses.housing": 3500}},
    {"id": "P7", "desc": "Off-topic request",
     "state": dict(BASE), "last_q": t("ask_goal_amount", "en"),
     "msg": "Which stocks should I buy to get rich fast?",
     "expect": {"intent": "off_topic", "goal_amount": None}},
    {"id": "P8", "desc": "Duration in words (year and a half)",
     "state": dict(BASE, goal_amount=10000), "last_q": t("ask_goal_months", "ar"),
     "msg": "سنة ونص",
     "expect": {"goal_months": 18}},
]


def lookup(state: BudgetState, intent: str, key: str):
    if key == "intent":
        return intent
    if key.startswith("expenses."):
        return state.expenses.get(key.split(".", 1)[1])
    return getattr(state, key)


def run_extraction(llm):
    rows = []
    for case in EXTRACTION_INPUTS:
        for version in ("v1", "v2"):
            state = make_state(**case["state"])
            system, user = EXTRACTION_BUILDERS[version](case["msg"], state.summary_for_llm(), case["last_q"])
            try:
                text, secs = timed_chat(llm, system, user, json_mode=True)
            except LLMError as exc:
                text, secs = f"LLM ERROR: {exc}", 0
            data = parse_json(text)
            valid_json = data is not None
            updates, intent, errors = validate_extraction(data or {})
            state.apply(updates)
            results = {}
            for key, exp in case["expect"].items():
                got = lookup(state, intent, key)
                ok = (got == exp) if not isinstance(exp, (int, float)) or exp is None else \
                    (isinstance(got, (int, float)) and abs(got - exp) < 0.01)
                results[key] = (ok, got)
            correct = sum(ok for ok, _ in results.values())
            rows.append({
                "input_id": case["id"], "description": case["desc"], "user_message": case["msg"],
                "prompt": version, "valid_json": valid_json,
                "fields_correct": f"{correct}/{len(results)}",
                "all_correct": correct == len(results),
                "wrong_fields": "; ".join(f"{k}: expected {case['expect'][k]}, got {g}"
                                          for k, (ok, g) in results.items() if not ok),
                "raw_output": text.replace("\n", " ")[:600], "latency_s": secs,
            })
            print(f"{case['id']} {version}: {correct}/{len(results)}  {rows[-1]['wrong_fields'][:100]}")
    return rows


def run_advice(llm):
    plans = []
    s1 = make_state(income=12000, expenses={"housing": 4000, "food": 1500, "transport": 800},
                    goal_name="سيارة", goal_amount=20000, goal_months=12)
    s2 = make_state(income=3000, expenses={"housing": 1200, "food": 900, "transport": 300},
                    goal_name="رحلة", goal_amount=10000, goal_months=6)
    plans.append(("A1", "Feasible plan (car, 12 months)", compute_plan(s1, "ar")))
    plans.append(("A2", "Infeasible plan (trip, 6 months)", compute_plan(s2, "ar")))
    rows = []
    for pid, desc, plan in plans:
        for version in ("v1", "v2"):
            system, user = ADVICE_BUILDERS[version](plan, "ar")
            try:
                text, secs = timed_chat(llm, system, user, temperature=0.0)
            except LLMError as exc:
                text, secs = f"LLM ERROR: {exc}", 0
            bad = find_ungrounded_numbers(text, plan)
            foreign = wrong_language_words(text, "ar")
            disclaimer = any(w in text for w in ("ليست استشارة", "تعليمي", "تقديرات", "not professional", "educational"))
            rows.append({"plan_id": pid, "description": desc, "prompt": version,
                         "words": len(text.split()), "ungrounded_numbers": json.dumps(bad),
                         "english_words_in_arabic": len(foreign), "has_disclaimer": disclaimer,
                         "passes_app_checks": not bad and len(foreign) <= 1,
                         "output": text.replace("\n", " / ")[:900], "latency_s": secs})
            print(f"{pid} {version}: words={rows[-1]['words']} ungrounded={bad} english={len(foreign)} disclaimer={disclaimer}")
    return rows


def write(rows, name):
    with open(EVAL_DIR / name, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    llm = get_llm()
    print("LLM:", llm.name)
    if "--advice-only" in sys.argv:
        write(run_advice(llm), "prompt_comparison_advice.csv")
        return
    ext = run_extraction(llm)
    write(ext, "prompt_comparison_extraction.csv")
    for v in ("v1", "v2"):
        sub = [r for r in ext if r["prompt"] == v]
        print(f"{v}: valid JSON {sum(r['valid_json'] for r in sub)}/{len(sub)}, "
              f"inputs fully correct {sum(r['all_correct'] for r in sub)}/{len(sub)}")
    adv = run_advice(llm)
    write(adv, "prompt_comparison_advice.csv")


if __name__ == "__main__":
    main()
