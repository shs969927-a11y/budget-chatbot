# T3 – Challenging case

**Scenario:** Student allowance with Arabic-Indic digits; user removes one expense and corrects another in the same message; the goal is NOT feasible; after the plan the user changes the deadline and the plan is recalculated.

**Expected:** Phone expense removed and food corrected without restarting; plan says goal not feasible and suggests ~20 months; after changing to 18 months the plan is recalculated and becomes feasible.

**LLM:** `rule-based (no LLM)` · prompt `v2`

**BOT:** أهلًا! أنا مساعدك لتخطيط الميزانية الشخصية 💰
سأجمع منك: الدخل الشهري، المصاريف الأساسية، وهدفك المالي، ثم أقترح عليك ميزانية شهرية.
لنبدأ: كم دخلك الشهري (الراتب أو المكافأة)؟

---
**USER (turn 1):** `مكافأتي ٣ آلاف ريال`

**BOT:** تم ✅ الدخل الشهري: 3,000 SAR.

ما هي مصاريفك الأساسية الشهرية؟ (مثل: الإيجار، الأكل، المواصلات، الفواتير، الجوال...) اذكر كل بند مع مبلغه.

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": 3000.0, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 2):** `السكن ١٢٠٠ والأكل ٨٠٠ والجوال ١٠٠ والمواصلات ٣٠٠`

**BOT:** تم ✅ السكن / الإيجار: 1,200 SAR، الطعام والمقاضي: 800 SAR، الجوال والإنترنت: 100 SAR، المواصلات: 300 SAR.

ما هو هدفك المالي، وكم المبلغ الذي تريد ادخاره؟ (مثال: أبغى أجمع ١٥ ألف لسيارة)

<sub>NLU source: rule_fallback · intent: provide_info · stage: collecting · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {"housing": 1200.0, "food": 800.0, "communication": 100.0, "transport": 300.0}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 3):** `أبي أجمع ١٠ آلاف لرحلة خلال ٦ أشهر`

**BOT:** تم ✅ مبلغ الهدف: 10,000 SAR، مدة الهدف بالأشهر: 6 شهر.

هذا ملخص ما جمعته:
- **الدخل الشهري:** 3,000 SAR
- **المصاريف الأساسية:**
    - السكن / الإيجار: 1,200 SAR
    - الطعام والمقاضي: 800 SAR
    - الجوال والإنترنت: 100 SAR
    - المواصلات: 300 SAR
    - **المجموع:** 2,400 SAR
- **الهدف:** هدف ادخار — 10,000 SAR خلال 6 شهر

هل المعلومات صحيحة؟ اكتب **نعم** لإنشاء الميزانية، أو اكتب أي تعديل (مثلًا: الإيجار ٣٠٠٠ مو ٢٥٠٠، أو أضف مصروف).

<sub>NLU source: rule_fallback · intent: provide_info · stage: confirming · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": 10000.0, "goal_months": 6.0, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 4):** `لا، الجوال ما أدفعه أهلي يدفعونه، والأكل صار ٩٠٠`

**BOT:** تم التعديل ✏️ الطعام والمقاضي: 800 SAR ← 900 SAR.

هذا ملخص ما جمعته:
- **الدخل الشهري:** 3,000 SAR
- **المصاريف الأساسية:**
    - السكن / الإيجار: 1,200 SAR
    - الطعام والمقاضي: 900 SAR
    - الجوال والإنترنت: 100 SAR
    - المواصلات: 300 SAR
    - **المجموع:** 2,500 SAR
- **الهدف:** هدف ادخار — 10,000 SAR خلال 6 شهر

هل المعلومات صحيحة؟ اكتب **نعم** لإنشاء الميزانية، أو اكتب أي تعديل (مثلًا: الإيجار ٣٠٠٠ مو ٢٥٠٠، أو أضف مصروف).

<sub>NLU source: rule_fallback · intent: provide_info · stage: confirming · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {"food": 900.0}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": null, "current_savings": null, "unclear": []}
```
</details>

---
**USER (turn 5):** `تمام`

**BOT:** ### 📊 الميزانية الشهرية المقترحة
| البند | المبلغ | النسبة من الدخل |
|---|---|---|
| المصاريف الأساسية | 2,500 SAR | 83.3% |
| ادخار للهدف | 425 SAR | 14.2% |
| صندوق الطوارئ | 0 SAR | 0.0% |
| مصروف مرن (ترفيه/شخصي) | 75 SAR | 2.5% |

**الهدف:** هدف ادخار — المتبقي 10,000 SAR خلال 6 شهر

**الادخار المطلوب شهريًا:** 1,667 SAR

⚠️ الهدف غير قابل للتحقيق في المدة المطلوبة بالدخل الحالي.

بادخار 425 SAR شهريًا ستحتاج تقريبًا **24 شهر**، أو تقليل مصاريفك بمقدار 1,242 SAR شهريًا.

💡 1) راجع أكبر بنود مصاريفك (السكن / الإيجار، الطعام والمقاضي) وحاول تخفيض أحدها ولو بنسبة بسيطة.
2) فكّر في تمديد مدة الهدف إلى 24 شهر أو تقليل مبلغ الهدف.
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
**USER (turn 6):** `طيب خلها خلال سنة ونص`

**BOT:** تم التعديل ✏️ مدة الهدف بالأشهر: 6 شهر ← 12 شهر.

تم تحديث الخطة بناءً على التعديل 👇

### 📊 الميزانية الشهرية المقترحة
| البند | المبلغ | النسبة من الدخل |
|---|---|---|
| المصاريف الأساسية | 2,500 SAR | 83.3% |
| ادخار للهدف | 425 SAR | 14.2% |
| صندوق الطوارئ | 0 SAR | 0.0% |
| مصروف مرن (ترفيه/شخصي) | 75 SAR | 2.5% |

**الهدف:** هدف ادخار — المتبقي 10,000 SAR خلال 12 شهر

**الادخار المطلوب شهريًا:** 834 SAR

⚠️ الهدف غير قابل للتحقيق في المدة المطلوبة بالدخل الحالي.

بادخار 425 SAR شهريًا ستحتاج تقريبًا **24 شهر**، أو تقليل مصاريفك بمقدار 409 SAR شهريًا.

💡 1) راجع أكبر بنود مصاريفك (السكن / الإيجار، الطعام والمقاضي) وحاول تخفيض أحدها ولو بنسبة بسيطة.
2) فكّر في تمديد مدة الهدف إلى 24 شهر أو تقليل مبلغ الهدف.
3) سجّل مصاريفك المرنة أسبوعيًا حتى لا تتجاوز المبلغ المخصص.
هذه تقديرات تعليمية وليست استشارة مالية متخصصة.

يمكنك تعديل أي قيمة وسأعيد حساب الخطة، أو اكتب «ابدأ من جديد».

<sub>NLU source: rule_fallback · intent: provide_info · stage: done · 0.0s</sub>

<details><summary>Raw NLU JSON</summary>

```json
{"intent": "provide_info", "income": null, "currency": null, "expenses": {}, "remove_expenses": [], "goal_name": null, "goal_amount": null, "goal_months": 12, "current_savings": null, "unclear": []}
```
</details>

---
## Result: **FAIL**

4/17 checks failed: turn 4: state.expenses.communication: expected None, got 100.0 | turn 5: plan.months_needed_at_proposed_saving: expected 20, got 24 | turn 6: state.goal_months: expected 18, got 12 | turn 6: plan.feasible: expected True, got False

Final state: income=3000.0; expenses={'housing': 1200.0, 'food': 900.0, 'communication': 100.0, 'transport': 300.0}; goal=None/10000.0/12m; stage=done; plan.feasible=False, required/month=834, months_needed=24; advice_source=template