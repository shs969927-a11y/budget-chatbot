# T1 – Normal case 1

**Scenario:** Arabic user gives information step by step (one field per turn), then confirms.

**Expected:** Bot asks for each missing field in order (income -> expenses -> goal -> months), shows a summary, and after 'نعم' produces a feasible budget with required saving 1,667 SAR/month.

**LLM:** `rule-based (no LLM)` · prompt `v2`

**BOT:** أهلًا! أنا مساعدك لتخطيط الميزانية الشخصية 💰
سأجمع منك: الدخل الشهري، المصاريف الأساسية، وهدفك المالي، ثم أقترح عليك ميزانية شهرية.
لنبدأ: كم دخلك الشهري (الراتب أو المكافأة)؟

---
**USER (turn 1):** `راتبي ١٢ ألف`

**BOT:** تم ✅ الدخل الشهري: 12,000 SAR.

ما هي مصاريفك الأساسية الشهرية؟ (مثل: الإيجار، الأكل، المواصلات، الفواتير، الجوال...) اذكر كل بند مع مبلغه.

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": 12000.0, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 2):** `الإيجار ٣٥٠٠ والأكل ١٥٠٠ والمواصلات ٨٠٠`

**BOT:** تم ✅ السكن / الإيجار: 3,500 SAR، الطعام والمقاضي: 1,500 SAR، المواصلات: 800 SAR.

ما هو هدفك المالي، وكم المبلغ الذي تريد ادخاره؟ (مثال: أبغى أجمع ١٥ ألف لسيارة)

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {"housing": 3500.0, "food": 1500.0, "transport": 800.0}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 3):** `أبغى أجمع ٢٠ ألف لسيارة`

**BOT:** تم ✅ مبلغ الهدف: 20,000 SAR.

خلال كم شهر تريد الوصول لهذا الهدف؟

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": 20000.0, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 4):** `خلال سنة`

**BOT:** تم ✅ مدة الهدف بالأشهر: 12 شهر.

هذا ملخص ما جمعته:
- **الدخل الشهري:** 12,000 SAR
- **المصاريف الأساسية:**
    - السكن / الإيجار: 3,500 SAR
    - الطعام والمقاضي: 1,500 SAR
    - المواصلات: 800 SAR
    - **المجموع:** 5,800 SAR
- **الهدف:** هدف ادخار — 20,000 SAR خلال 12 شهر

هل المعلومات صحيحة؟ اكتب **نعم** لإنشاء الميزانية، أو اكتب أي تعديل (مثلًا: الإيجار ٣٠٠٠ مو ٢٥٠٠، أو أضف مصروف).

<sub>NLU source: rule_fallback · intent: provide_info · stage: confirming · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": 12, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 5):** `نعم`

**BOT:** ### 📊 الميزانية الشهرية المقترحة
| البند | المبلغ | النسبة من الدخل |
|---|---|---|
| المصاريف الأساسية | 5,800 SAR | 48.3% |
| ادخار للهدف | 1,667 SAR | 13.9% |
| صندوق الطوارئ | 1,200 SAR | 10.0% |
| مصروف مرن (ترفيه/شخصي) | 3,333 SAR | 27.8% |

**الهدف:** هدف ادخار — المتبقي 20,000 SAR خلال 12 شهر

**الادخار المطلوب شهريًا:** 1,667 SAR

✅ الهدف قابل للتحقيق في المدة المطلوبة.

💡 1) راجع أكبر بنود مصاريفك (السكن / الإيجار، الطعام والمقاضي) وحاول تخفيض أحدها ولو بنسبة بسيطة.
2) حوّل 1,667 SAR لحساب ادخار منفصل أول ما يوصل الراتب.
3) سجّل مصاريفك المرنة أسبوعيًا حتى لا تتجاوز المبلغ المخصص.
هذه تقديرات تعليمية وليست استشارة مالية متخصصة.

يمكنك تعديل أي قيمة وسأعيد حساب الخطة، أو اكتب «ابدأ من جديد».

<sub>NLU source: rule_fallback · intent: confirm · stage: done · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "confirm", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
## Result: **PASS**

All 10 checks passed.

Final state: income=12000.0; expenses={'housing': 3500.0, 'food': 1500.0, 'transport': 800.0}; goal=None/20000.0/12m; stage=done; plan.feasible=True, required/month=1667, months_needed=12; advice_source=template