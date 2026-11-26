# T6 – Failure case (LLM unavailable)

**Scenario:** The LLM server is unreachable (wrong URL). User sends a normal message.

**Expected:** Application does not crash; it shows a clear warning that the LLM is unavailable and uses the rule-based backup parser, which still captures income 6000 and rent 1500.

**LLM:** `openai-compatible:unreachable-model` · prompt `v2`

**BOT:** أهلًا! أنا مساعدك لتخطيط الميزانية الشخصية 💰
سأجمع منك: الدخل الشهري، المصاريف الأساسية، وهدفك المالي، ثم أقترح عليك ميزانية شهرية.
لنبدأ: كم دخلك الشهري (الراتب أو المكافأة)؟

---
**USER (turn 1):** `راتبي 6000 والإيجار 1500`

> ⚠️ تعذر الاتصال بنموذج اللغة (APIConnectionError: Connection error.). تم استخدام المحلل الاحتياطي البسيط، لذا راجع القيم المسجلة.

**BOT:** تم ✅ الدخل الشهري: 6,000 SAR، السكن / الإيجار: 1,500 SAR.

ما هو هدفك المالي، وكم المبلغ الذي تريد ادخاره؟ (مثال: أبغى أجمع ١٥ ألف لسيارة)

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.5s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": 6000.0, "currency": null, "expenses": {"housing": 1500.0}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
## Result: **PASS**

All 4 checks passed.

Final state: income=6000.0; expenses={'housing': 1500.0}; goal=None/None/Nonem; stage=collecting