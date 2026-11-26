# T4 – Ambiguous / incomplete input

**Scenario:** User starts with no numbers, gives a salary RANGE, then a vague goal amount.

**Expected:** Bot does not guess: it asks for the income, asks for one exact number when a range is given, accepts the short answer '٨ آلاف' using the last question, and keeps asking for the goal amount when it is vague. Stage stays 'collecting'.

**LLM:** `rule-based (no LLM)` · prompt `v2`

**BOT:** أهلًا! أنا مساعدك لتخطيط الميزانية الشخصية 💰
سأجمع منك: الدخل الشهري، المصاريف الأساسية، وهدفك المالي، ثم أقترح عليك ميزانية شهرية.
لنبدأ: كم دخلك الشهري (الراتب أو المكافأة)؟

---
**USER (turn 1):** `أبغى أوفر فلوس`

**BOT:** أنا هنا لمساعدتك في بناء ميزانية شهرية. أحتاج منك بعض المعلومات أولًا.

كم دخلك الشهري الصافي؟

<sub>NLU source: rule_fallback · intent: question · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "question", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 2):** `راتبي تقريبًا بين ٧ و ٩ آلاف`

**BOT:** تم ✅ الدخل الشهري: 9,000 SAR.

ما هي مصاريفك الأساسية الشهرية؟ (مثل: الإيجار، الأكل، المواصلات، الفواتير، الجوال...) اذكر كل بند مع مبلغه.

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": 9000.0, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 3):** `٨ آلاف`

**BOT:** تم ✅ مصاريف أساسية أخرى: 8,000 SAR.

ما هو هدفك المالي، وكم المبلغ الذي تريد ادخاره؟ (مثال: أبغى أجمع ١٥ ألف لسيارة)

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {"other": 8000.0}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 4):** `الإيجار ٢٠٠٠`

**BOT:** تم ✅ السكن / الإيجار: 2,000 SAR.

⚠️ تنبيه: مجموع مصاريفك الأساسية (10,000 SAR) أكبر من دخلك (9,000 SAR).

ما هو هدفك المالي، وكم المبلغ الذي تريد ادخاره؟ (مثال: أبغى أجمع ١٥ ألف لسيارة)

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {"housing": 2000.0}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 5):** `أبي أجمع مبلغ كويس`

**BOT:** أنا هنا لمساعدتك في بناء ميزانية شهرية. أحتاج منك بعض المعلومات أولًا.

ما هو هدفك المالي، وكم المبلغ الذي تريد ادخاره؟ (مثال: أبغى أجمع ١٥ ألف لسيارة)

<sub>NLU source: rule_fallback · intent: question · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "question", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
## Result: **FAIL**

2/7 checks failed: turn 2: state.income: expected None, got 9000.0 | turn 3: state.income: expected 8000, got 9000.0

Final state: income=9000.0; expenses={'other': 8000.0, 'housing': 2000.0}; goal=None/None/Nonem; stage=collecting