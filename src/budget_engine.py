"""Deterministic budget calculations.

All arithmetic is done here in Python - NOT by the LLM - so the numbers in the
final plan are always correct and reproducible. The LLM only explains them.
"""
from __future__ import annotations

import math

from categories import label
from state import BudgetState

NEEDS_TARGET_PCT = 50      # 50/30/20 rule of thumb: needs <= 50 % of income
SAVINGS_TARGET_PCT = 20    # savings >= 20 % of income
EMERGENCY_SHARE_OF_LEFTOVER = 0.30
EMERGENCY_CAP_PCT_OF_INCOME = 0.10
MAX_GOAL_SHARE_WHEN_TIGHT = 0.85  # if goal is not feasible, save 85 % of what is left


def _pct(part: float, whole: float) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def compute_plan(state: BudgetState, lang: str = "en") -> dict:
    income = float(state.income)
    expenses = {k: float(v) for k, v in state.expenses.items()}
    total_essentials = round(sum(expenses.values()))
    remaining = round(income - total_essentials)

    goal_amount = float(state.goal_amount)
    saved = float(state.current_savings or 0)
    to_save = max(0.0, goal_amount - saved)
    months = int(state.goal_months)
    required = math.ceil(to_save / months) if to_save > 0 else 0

    warnings = []
    goal_saving = emergency = flexible = 0
    months_needed = months
    shortfall = 0

    if remaining <= 0:
        feasible = False
        months_needed = None
        shortfall = required
        warnings.append("expenses_exceed_income")
    elif remaining >= required:
        feasible = True
        goal_saving = required
        leftover = remaining - required
        emergency = round(min(leftover * EMERGENCY_SHARE_OF_LEFTOVER, income * EMERGENCY_CAP_PCT_OF_INCOME))
        flexible = leftover - emergency
    else:
        feasible = False
        goal_saving = math.floor(remaining * MAX_GOAL_SHARE_WHEN_TIGHT)
        flexible = remaining - goal_saving
        months_needed = math.ceil(to_save / goal_saving) if goal_saving > 0 else None
        shortfall = required - goal_saving

    essentials_pct = _pct(total_essentials, income)
    if essentials_pct > 70:
        warnings.append("essentials_above_70pct")
    savings_pct = _pct(goal_saving + emergency, income)
    if feasible and savings_pct < SAVINGS_TARGET_PCT:
        warnings.append("savings_below_20pct")

    largest = sorted(expenses.items(), key=lambda kv: kv[1], reverse=True)[:2]

    allocation = [
        {"item": "essential_expenses", "amount": total_essentials, "pct_of_income": essentials_pct},
        {"item": "goal_saving", "amount": goal_saving, "pct_of_income": _pct(goal_saving, income)},
        {"item": "emergency_fund", "amount": emergency, "pct_of_income": _pct(emergency, income)},
        {"item": "flexible_spending", "amount": flexible, "pct_of_income": _pct(flexible, income)},
    ]
    if remaining < 0:
        allocation.append({"item": "monthly_deficit", "amount": -remaining, "pct_of_income": _pct(-remaining, income)})

    return {
        "currency": state.currency,
        "monthly_income": round(income),
        "essential_expenses": {label(k, lang): round(v) for k, v in expenses.items()},
        "total_essential_expenses": total_essentials,
        "essentials_pct_of_income": essentials_pct,
        "remaining_after_essentials": remaining,
        "goal": {
            "name": state.goal_name or ("هدف ادخار" if lang == "ar" else "Savings goal"),
            "target_amount": round(goal_amount),
            "already_saved": round(saved),
            "still_to_save": round(to_save),
            "months": months,
            "required_monthly_saving": required,
        },
        "feasible": feasible,
        "proposed_monthly_goal_saving": goal_saving,
        "months_needed_at_proposed_saving": months_needed,
        "monthly_shortfall": shortfall,
        "allocation": allocation,
        "largest_expenses": [label(k, lang) for k, _ in largest],
        "benchmarks": {"needs_max_pct": NEEDS_TARGET_PCT, "savings_min_pct": SAVINGS_TARGET_PCT},
        "warnings": warnings,
    }


def allowed_numbers(plan: dict) -> set[float]:
    """Every number that appears in the plan (used to check the LLM advice for invented numbers)."""
    nums: set[float] = set()

    def walk(obj):
        if isinstance(obj, bool):
            return
        if isinstance(obj, (int, float)):
            nums.add(round(float(obj), 1))
        elif isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(plan)
    return nums
