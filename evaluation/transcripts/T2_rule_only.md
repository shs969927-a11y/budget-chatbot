# T2 – Normal case 2

**Scenario:** English user gives ALL fields in one long message, then confirms.

**Expected:** All 4 required fields and 4 expense items are extracted from one message; bot skips straight to the confirmation summary; plan shows 1,000 SAR/month required saving and is feasible.

**LLM:** `rule-based (no LLM)` · prompt `v2`

**BOT:** Hi! I'm your personal budget planner 💰
I'll collect your monthly income, essential expenses and financial goal, then propose a monthly budget.
Let's start: what is your monthly income (salary or allowance)?

---
**USER (turn 1):** `Hi, I earn 8,000 SAR a month. Rent is 2,500, groceries 1,200, transport 600 and my phone bill is 150. I want to save 10k for a laptop within 10 months.`

**BOT:** Got it ✅ monthly income: 8,000 SAR, goal amount: 10,000 SAR, goal duration (months): 10 months, Housing / Rent: 2,500 SAR, Food & Groceries: 1,200 SAR, Transportation: 600 SAR, Phone & Internet: 150 SAR.

Here is what I have collected:
- **Monthly income:** 8,000 SAR
- **Essential expenses:**
    - Housing / Rent: 2,500 SAR
    - Food & Groceries: 1,200 SAR
    - Transportation: 600 SAR
    - Phone & Internet: 150 SAR
    - **Total:** 4,450 SAR
- **Goal:** Savings goal — 10,000 SAR in 10 months

Is this correct? Type **yes** to build the budget, or type any correction (e.g. rent is 3000 not 2500, or add an expense).

<sub>NLU source: rule_fallback · intent: provide_info · stage: confirming · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": 8000.0, "currency": null, "expenses": {"housing": 2500.0, "food": 1200.0, "transport": 600.0, "communication": 150.0}, "remove_expenses": [], "goal_name": null, "goal_amount": 10000.0, "goal_months": 10.0, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 2):** `yes that's correct`

**BOT:** ### 📊 Proposed monthly budget
| Item | Amount | % of income |
|---|---|---|
| Essential expenses | 4,450 SAR | 55.6% |
| Goal saving | 1,000 SAR | 12.5% |
| Emergency fund | 765 SAR | 9.6% |
| Flexible spending | 1,785 SAR | 22.3% |

**Goal:** Savings goal — 10,000 SAR left to save in 10 months

**Required monthly saving:** 1,000 SAR

✅ The goal is achievable in the requested time.

💡 1) Review your largest expenses (Housing / Rent, Food & Groceries) and try to reduce one of them, even slightly.
2) Move 1,000 SAR to a separate savings account as soon as you get paid.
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
## Result: **PASS**

All 11 checks passed.

Final state: income=8000.0; expenses={'housing': 2500.0, 'food': 1200.0, 'transport': 600.0, 'communication': 150.0}; goal=None/10000.0/10m; stage=done; plan.feasible=True, required/month=1000, months_needed=10; advice_source=template