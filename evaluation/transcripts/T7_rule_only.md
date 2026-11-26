# T7 – Challenging case 2 (deficit)

**Scenario:** Essential expenses are higher than income.

**Expected:** Bot warns immediately that expenses exceed income; plan is marked not feasible and shows a monthly deficit row.

**LLM:** `rule-based (no LLM)` · prompt `v2`

**BOT:** Hi! I'm your personal budget planner 💰
I'll collect your monthly income, essential expenses and financial goal, then propose a monthly budget.
Let's start: what is your monthly income (salary or allowance)?

---
**USER (turn 1):** `I make 4000 a month. Rent 3000, food 1200 and a car loan of 500.`

**BOT:** Got it ✅ monthly income: 4,000 SAR, Housing / Rent: 3,000 SAR, Food & Groceries: 1,200 SAR, Transportation: 500 SAR.

⚠️ Note: your essential expenses (4,700 SAR) are higher than your income (4,000 SAR).

What is your financial goal and how much do you want to save? (e.g. save 15,000 for a car)

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": 4000.0, "currency": null, "expenses": {"housing": 3000.0, "food": 1200.0, "transport": 500.0}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 2):** `I want to save 5000 for an emergency fund in 5 months`

**BOT:** Got it ✅ goal amount: 5,000 SAR, goal duration (months): 5 months.

Here is what I have collected:
- **Monthly income:** 4,000 SAR
- **Essential expenses:**
    - Housing / Rent: 3,000 SAR
    - Food & Groceries: 1,200 SAR
    - Transportation: 500 SAR
    - **Total:** 4,700 SAR
- **Goal:** Savings goal — 5,000 SAR in 5 months

Is this correct? Type **yes** to build the budget, or type any correction (e.g. rent is 3000 not 2500, or add an expense).

<sub>NLU source: rule_fallback · intent: provide_info · stage: confirming · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": 5000.0, "goal_months": 5.0, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 3):** `yes`

**BOT:** ### 📊 Proposed monthly budget
| Item | Amount | % of income |
|---|---|---|
| Essential expenses | 4,700 SAR | 117.5% |
| Goal saving | 0 SAR | 0.0% |
| Emergency fund | 0 SAR | 0.0% |
| Flexible spending | 0 SAR | 0.0% |
| Monthly deficit | 700 SAR | 17.5% |

**Goal:** Savings goal — 5,000 SAR left to save in 5 months

**Required monthly saving:** 1,000 SAR

⚠️ The goal is NOT achievable in the requested time with the current income.

💡 1) Review your largest expenses (Housing / Rent, Food & Groceries) and try to reduce one of them, even slightly.
2) Consider extending the goal to a longer period months or lowering the target amount.
3) Track your flexible spending weekly so you stay within the budget.
This is an educational estimate, not professional financial advice.

You can change any value and I'll recalculate, or type “start over”.

<sub>NLU source: rule_fallback · intent: confirm · stage: done · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "confirm", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
## Result: **FAIL**

1/8 checks failed: turn 1: state.expenses.debt: expected 500, got None

Final state: income=4000.0; expenses={'housing': 3000.0, 'food': 1200.0, 'transport': 500.0}; goal=None/5000.0/5m; stage=done; plan.feasible=False, required/month=1000, months_needed=None; advice_source=template