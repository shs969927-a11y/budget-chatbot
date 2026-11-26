"""Dialogue state (slots) for the budget-planning task + validation of LLM output.

The LLM never writes to the state directly. Its JSON is first validated here;
invalid values are rejected with an error code and the previous value is kept.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

import config
from categories import normalize_category
from text_utils import to_number

REQUIRED_SLOTS = ["income", "expenses", "goal_amount", "goal_months"]
VALID_INTENTS = {"provide_info", "correction", "confirm", "deny", "restart",
                 "question", "off_topic", "greeting"}


@dataclass
class BudgetState:
    income: float | None = None
    currency: str = config.DEFAULT_CURRENCY
    expenses: dict = field(default_factory=dict)
    goal_name: str | None = None
    goal_amount: float | None = None
    goal_months: int | None = None
    current_savings: float = 0.0
    # dialogue bookkeeping
    stage: str = "collecting"          # collecting -> confirming -> done
    unclear: list = field(default_factory=list)
    lang: str = "ar"
    turns: int = 0

    # ------------------------------------------------------------------
    def missing_slots(self) -> list[str]:
        missing = []
        if self.income is None:
            missing.append("income")
        if not self.expenses:
            missing.append("expenses")
        if self.goal_amount is None:
            missing.append("goal_amount")
        if self.goal_months is None:
            missing.append("goal_months")
        return missing

    def is_complete(self) -> bool:
        return not self.missing_slots()

    def summary_for_llm(self) -> dict:
        """Compact view of filled slots sent to the extraction prompt (V2)."""
        return {
            "income": self.income,
            "currency": self.currency,
            "expenses": self.expenses,
            "goal_name": self.goal_name,
            "goal_amount": self.goal_amount,
            "goal_months": self.goal_months,
            "current_savings": self.current_savings,
            "stage": self.stage,
        }

    def to_dict(self) -> dict:
        return asdict(self)

    # ------------------------------------------------------------------
    def apply(self, updates: dict) -> list[str]:
        """Apply already-validated updates. Returns list of human-readable changes."""
        changes = []
        for key in ("income", "currency", "goal_name", "goal_amount", "goal_months", "current_savings"):
            if key in updates:
                old = getattr(self, key)
                new = updates[key]
                if old != new:
                    setattr(self, key, new)
                    changes.append(("updated" if old not in (None, 0.0, "") else "set", key, old, new))
                if key in self.unclear:
                    self.unclear.remove(key)
        for cat, amount in updates.get("expenses", {}).items():
            old = self.expenses.get(cat)
            if old != amount:
                self.expenses[cat] = amount
                changes.append(("updated" if old is not None else "set", f"expenses.{cat}", old, amount))
            if "expenses" in self.unclear:
                self.unclear.remove("expenses")
        for cat in updates.get("remove_expenses", []):
            if cat in self.expenses:
                old = self.expenses.pop(cat)
                changes.append(("removed", f"expenses.{cat}", old, None))
        # Fix from test iteration 1 (T3): the LLM sometimes flags a field as "unclear"
        # although the user did not mention it. Only accept the flag for fields that are
        # still missing, so an already-confirmed value can never block the conversation.
        for name in updates.get("unclear", []):
            if name in self.missing_slots() and name not in self.unclear:
                self.unclear.append(name)
        return changes


# ----------------------------------------------------------------------
# Validation of the raw JSON produced by the LLM (or the rule parser)
# ----------------------------------------------------------------------
def _valid_amount(value, allow_zero=False):
    num = to_number(value)
    if num is None:
        return None, "not_a_number"
    if num < 0:
        return None, "negative"
    if num == 0 and not allow_zero:
        return None, "zero"
    if num > config.MAX_AMOUNT:
        return None, "too_large"
    return round(num, 2), None


def validate_extraction(raw: dict) -> tuple[dict, str, list[tuple[str, str]]]:
    """Return (clean_updates, intent, errors). errors = [(field, error_code)]."""
    if not isinstance(raw, dict):
        return {}, "question", [("message", "unparsed")]

    intent = str(raw.get("intent") or "provide_info").strip().lower()
    if intent not in VALID_INTENTS:
        intent = "provide_info"

    clean: dict = {}
    errors: list[tuple[str, str]] = []

    for key in ("income", "goal_amount"):
        if raw.get(key) not in (None, "", "null"):
            val, err = _valid_amount(raw[key])
            if err:
                errors.append((key, err))
            else:
                clean[key] = val

    if raw.get("current_savings") not in (None, "", "null"):
        val, err = _valid_amount(raw["current_savings"], allow_zero=True)
        if err:
            errors.append(("current_savings", err))
        else:
            clean["current_savings"] = val

    if raw.get("goal_months") not in (None, "", "null"):
        months = to_number(raw["goal_months"])
        if months is None:
            errors.append(("goal_months", "not_a_number"))
        elif months < 0:
            errors.append(("goal_months", "negative"))
        elif months == 0:
            errors.append(("goal_months", "zero"))
        elif months > config.MAX_GOAL_MONTHS:
            errors.append(("goal_months", "too_large"))
        else:
            clean["goal_months"] = int(round(months + 0.49))  # round partial months up

    if raw.get("goal_name"):
        clean["goal_name"] = str(raw["goal_name"]).strip()[:60]

    cur = raw.get("currency")
    if isinstance(cur, str) and 2 <= len(cur.strip()) <= 4 and cur.strip().isalpha():
        clean["currency"] = cur.strip().upper()

    expenses = raw.get("expenses") or {}
    if isinstance(expenses, dict):
        clean_exp = {}
        for name, amount in expenses.items():
            cat = normalize_category(name) or "other"
            val, err = _valid_amount(amount, allow_zero=True)
            if err:
                errors.append((f"expenses.{cat}", err))
                continue
            if val == 0:
                clean.setdefault("remove_expenses", []).append(cat)
                continue
            clean_exp[cat] = clean_exp.get(cat, 0) + val
        if clean_exp:
            clean["expenses"] = clean_exp

    removes = raw.get("remove_expenses") or []
    if isinstance(removes, list):
        for name in removes:
            cat = normalize_category(name)
            if cat and cat not in clean.get("expenses", {}):
                clean.setdefault("remove_expenses", []).append(cat)

    unclear = raw.get("unclear") or []
    if isinstance(unclear, list):
        allowed = {"income", "expenses", "goal_amount", "goal_months", "goal_name", "current_savings"}
        clean["unclear"] = [u for u in unclear if u in allowed and u not in clean]
        # an expense mentioned vaguely
        clean["unclear"] += ["expenses" for u in unclear
                             if isinstance(u, str) and u.startswith("expenses") and "expenses" not in clean["unclear"]][:1]

    return clean, intent, errors
