# T5 – Unsupported / invalid input

**Scenario:** Empty message, negative salary, off-topic request (stock tips), then a zero-month deadline.

**Expected:** Empty input rejected without calling the LLM; negative salary rejected with an error and not stored; stock question refused politely as out of scope; '0 months' rejected; valid salary 5000 still accepted afterwards.

**LLM:** `rule-based (no LLM)` · prompt `v2`

**BOT:** أهلًا! أنا مساعدك لتخطيط الميزانية الشخصية 💰
سأجمع منك: الدخل الشهري، المصاريف الأساسية، وهدفك المالي، ثم أقترح عليك ميزانية شهرية.
لنبدأ: كم دخلك الشهري (الراتب أو المكافأة)؟

---
**USER (turn 1):** `   `

**BOT:** الرسالة فارغة. اكتب معلومة أو سؤالًا من فضلك.

<sub>NLU source: None · intent: None · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
null
```
</details>

---
**USER (turn 2):** `My salary is -5000`

**BOT:** ❌ monthly income cannot be negative

What is your monthly net income?

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": -5000.0, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 3):** `Which stocks should I buy to get rich fast?`

**BOT:** I'm here to help you build a monthly budget. I need a few details first.

What is your monthly net income?

<sub>NLU source: rule_fallback · intent: question · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "question", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 4):** `My salary is 5000`

**BOT:** Got it ✅ monthly income: 5,000 SAR.

What are your essential monthly expenses? (e.g. rent, food, transport, bills, phone...) Please give each item with its amount.

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": 5000.0, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 5):** `Rent 1500. I want to save 3000 in 0 months`

**BOT:** ❌ goal duration (months) cannot be zero

Got it ✅ goal amount: 3,000 SAR, Housing / Rent: 1,500 SAR.

In how many months do you want to reach this goal?

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {"housing": 1500.0}, "remove_expenses": [], "goal_name": null, "goal_amount": 3000.0, "goal_months": 0.0, "current_savings": null, "unclear": []}
```
</details>

---
## Result: **FAIL**

1/9 checks failed: turn 3: reply.debug.intent: expected 'off_topic', got 'question'

Final state: income=5000.0; expenses={'housing': 1500.0}; goal=None/3000.0/Nonem; stage=collecting