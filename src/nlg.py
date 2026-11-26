"""Response templates (natural-language generation) in Arabic and English.

Questions and confirmations are template-based so the conversation flow is
predictable and testable; the LLM is used for understanding (nlu.py) and for the
personalised advice (advice.py).
"""
from categories import label
from text_utils import fmt_money

T = {
    "welcome": {
        "ar": "أهلًا! أنا مساعدك لتخطيط الميزانية الشخصية 💰\nسأجمع منك: الدخل الشهري، المصاريف الأساسية، وهدفك المالي، ثم أقترح عليك ميزانية شهرية.\nلنبدأ: كم دخلك الشهري (الراتب أو المكافأة)؟",
        "en": "Hi! I'm your personal budget planner 💰\nI'll collect your monthly income, essential expenses and financial goal, then propose a monthly budget.\nLet's start: what is your monthly income (salary or allowance)?",
    },
    "ask_income": {
        "ar": "كم دخلك الشهري الصافي؟",
        "en": "What is your monthly net income?",
    },
    "ask_expenses": {
        "ar": "ما هي مصاريفك الأساسية الشهرية؟ (مثل: الإيجار، الأكل، المواصلات، الفواتير، الجوال...) اذكر كل بند مع مبلغه.",
        "en": "What are your essential monthly expenses? (e.g. rent, food, transport, bills, phone...) Please give each item with its amount.",
    },
    "ask_goal_amount": {
        "ar": "ما هو هدفك المالي، وكم المبلغ الذي تريد ادخاره؟ (مثال: أبغى أجمع ١٥ ألف لسيارة)",
        "en": "What is your financial goal and how much do you want to save? (e.g. save 15,000 for a car)",
    },
    "ask_goal_months": {
        "ar": "خلال كم شهر تريد الوصول لهذا الهدف؟",
        "en": "In how many months do you want to reach this goal?",
    },
    "ask_unclear": {
        "ar": "لم أفهم قيمة {field} بدقة. ممكن تكتب رقمًا واحدًا محددًا؟",
        "en": "I couldn't get an exact value for {field}. Could you give one specific number?",
    },
    "captured": {"ar": "تم ✅ {items}.", "en": "Got it ✅ {items}."},
    "updated": {"ar": "تم التعديل ✏️ {items}.", "en": "Updated ✏️ {items}."},
    "removed": {"ar": "تم حذف {items}.", "en": "Removed {items}."},
    "nothing_found": {
        "ar": "لم أجد معلومة جديدة في رسالتك.",
        "en": "I didn't find any new information in your message.",
    },
    "off_topic": {
        "ar": "عذرًا، أنا متخصص فقط في تخطيط الميزانية الشخصية ولا أستطيع المساعدة في هذا الطلب.",
        "en": "Sorry, I can only help with personal budget planning, not with that request.",
    },
    "question": {
        "ar": "أنا هنا لمساعدتك في بناء ميزانية شهرية. أحتاج منك بعض المعلومات أولًا.",
        "en": "I'm here to help you build a monthly budget. I need a few details first.",
    },
    "confirm_intro": {
        "ar": "هذا ملخص ما جمعته:",
        "en": "Here is what I have collected:",
    },
    "confirm_ask": {
        "ar": "هل المعلومات صحيحة؟ اكتب **نعم** لإنشاء الميزانية، أو اكتب أي تعديل (مثلًا: الإيجار ٣٠٠٠ مو ٢٥٠٠، أو أضف مصروف).",
        "en": "Is this correct? Type **yes** to build the budget, or type any correction (e.g. rent is 3000 not 2500, or add an expense).",
    },
    "deny": {
        "ar": "حسنًا، ما الذي تريد تعديله؟",
        "en": "OK, what would you like to change?",
    },
    "plan_updated": {
        "ar": "تم تحديث الخطة بناءً على التعديل 👇",
        "en": "Plan updated with your change 👇",
    },
    "done_hint": {
        "ar": "يمكنك تعديل أي قيمة وسأعيد حساب الخطة، أو اكتب «ابدأ من جديد».",
        "en": "You can change any value and I'll recalculate, or type “start over”.",
    },
    "restart": {
        "ar": "تمت إعادة البدء 🔄",
        "en": "Starting over 🔄",
    },
    "empty": {
        "ar": "الرسالة فارغة. اكتب معلومة أو سؤالًا من فضلك.",
        "en": "Your message is empty. Please type something.",
    },
    "too_long": {
        "ar": "الرسالة طويلة جدًا (الحد {n} حرف). اختصرها من فضلك.",
        "en": "Message is too long (limit {n} characters). Please shorten it.",
    },
    "llm_failed": {
        "ar": "⚠️ تعذر الاتصال بنموذج اللغة ({err}). تم استخدام المحلل الاحتياطي البسيط، لذا راجع القيم المسجلة.",
        "en": "⚠️ The language model is unavailable ({err}). A simple backup parser was used, so please double-check the captured values.",
    },
    "expenses_exceed": {
        "ar": "⚠️ تنبيه: مجموع مصاريفك الأساسية ({exp}) أكبر من دخلك ({inc}).",
        "en": "⚠️ Note: your essential expenses ({exp}) are higher than your income ({inc}).",
    },
}

FIELD_NAMES = {
    "income": {"ar": "الدخل الشهري", "en": "monthly income"},
    "expenses": {"ar": "المصاريف", "en": "expenses"},
    "goal_amount": {"ar": "مبلغ الهدف", "en": "goal amount"},
    "goal_months": {"ar": "مدة الهدف بالأشهر", "en": "goal duration (months)"},
    "goal_name": {"ar": "اسم الهدف", "en": "goal name"},
    "current_savings": {"ar": "المدخرات الحالية", "en": "current savings"},
    "currency": {"ar": "العملة", "en": "currency"},
}

ERRORS = {
    "negative": {"ar": "لا يمكن أن تكون {field} قيمة سالبة", "en": "{field} cannot be negative"},
    "zero": {"ar": "لا يمكن أن تكون {field} صفرًا", "en": "{field} cannot be zero"},
    "too_large": {"ar": "قيمة {field} كبيرة بشكل غير منطقي", "en": "{field} is unrealistically large"},
    "not_a_number": {"ar": "قيمة {field} ليست رقمًا", "en": "{field} is not a number"},
}


def t(key: str, lang: str, **kw) -> str:
    return T[key][lang].format(**kw)


def field_name(key: str, lang: str) -> str:
    if key.startswith("expenses."):
        return label(key.split(".", 1)[1], lang)
    return FIELD_NAMES.get(key, {}).get(lang, key)


def ask_for(slot: str, lang: str) -> str:
    return t(f"ask_{slot}", lang)


def format_value(key: str, value, currency: str, lang: str) -> str:
    if value is None:
        return "-"
    if key == "goal_months":
        return f"{int(value)} {'شهر' if lang == 'ar' else 'months'}"
    if key in ("goal_name", "currency"):
        return str(value)
    return fmt_money(value, currency)


def describe_changes(changes, currency: str, lang: str) -> str:
    parts = {"set": [], "updated": [], "removed": []}
    for kind, key, old, new in changes:
        name = field_name(key, lang)
        if kind == "removed":
            parts["removed"].append(name)
        elif kind == "updated":
            arrow = f"{format_value(key, old, currency, lang)} ← {format_value(key, new, currency, lang)}" if lang == "ar" \
                else f"{format_value(key, old, currency, lang)} → {format_value(key, new, currency, lang)}"
            parts["updated"].append(f"{name}: {arrow}")
        else:
            parts["set"].append(f"{name}: {format_value(key, new, currency, lang)}")
    sep = "، " if lang == "ar" else ", "
    lines = []
    if parts["set"]:
        lines.append(t("captured", lang, items=sep.join(parts["set"])))
    if parts["updated"]:
        lines.append(t("updated", lang, items=sep.join(parts["updated"])))
    if parts["removed"]:
        lines.append(t("removed", lang, items=sep.join(parts["removed"])))
    return "\n".join(lines)


def describe_errors(errors, lang: str) -> str:
    out = []
    for fld, code in errors:
        tmpl = ERRORS.get(code)
        if tmpl:
            out.append("❌ " + tmpl[lang].format(field=field_name(fld, lang)))
    return "\n".join(out)


def state_summary(state, lang: str) -> str:
    cur = state.currency
    if lang == "ar":
        lines = [f"- **الدخل الشهري:** {fmt_money(state.income, cur)}", "- **المصاريف الأساسية:**"]
    else:
        lines = [f"- **Monthly income:** {fmt_money(state.income, cur)}", "- **Essential expenses:**"]
    for k, v in state.expenses.items():
        lines.append(f"    - {label(k, lang)}: {fmt_money(v, cur)}")
    total = sum(state.expenses.values())
    goal_name = state.goal_name or ("هدف ادخار" if lang == "ar" else "Savings goal")
    if lang == "ar":
        lines.append(f"    - **المجموع:** {fmt_money(total, cur)}")
        lines.append(f"- **الهدف:** {goal_name} — {fmt_money(state.goal_amount, cur)} خلال {state.goal_months} شهر")
        if state.current_savings:
            lines.append(f"- **مدخرات حالية:** {fmt_money(state.current_savings, cur)}")
    else:
        lines.append(f"    - **Total:** {fmt_money(total, cur)}")
        lines.append(f"- **Goal:** {goal_name} — {fmt_money(state.goal_amount, cur)} in {state.goal_months} months")
        if state.current_savings:
            lines.append(f"- **Already saved:** {fmt_money(state.current_savings, cur)}")
    return "\n".join(lines)


ITEM_LABELS = {
    "essential_expenses": {"ar": "المصاريف الأساسية", "en": "Essential expenses"},
    "goal_saving": {"ar": "ادخار للهدف", "en": "Goal saving"},
    "emergency_fund": {"ar": "صندوق الطوارئ", "en": "Emergency fund"},
    "flexible_spending": {"ar": "مصروف مرن (ترفيه/شخصي)", "en": "Flexible spending"},
    "monthly_deficit": {"ar": "عجز شهري", "en": "Monthly deficit"},
}


def plan_markdown(plan: dict, lang: str) -> str:
    cur = plan["currency"]
    g = plan["goal"]
    if lang == "ar":
        head = "### 📊 الميزانية الشهرية المقترحة\n| البند | المبلغ | النسبة من الدخل |\n|---|---|---|"
    else:
        head = "### 📊 Proposed monthly budget\n| Item | Amount | % of income |\n|---|---|---|"
    rows = [f"| {ITEM_LABELS[a['item']][lang]} | {fmt_money(a['amount'], cur)} | {a['pct_of_income']}% |"
            for a in plan["allocation"]]
    if lang == "ar":
        status = "✅ الهدف قابل للتحقيق في المدة المطلوبة." if plan["feasible"] else "⚠️ الهدف غير قابل للتحقيق في المدة المطلوبة بالدخل الحالي."
        goal_lines = [
            f"**الهدف:** {g['name']} — المتبقي {fmt_money(g['still_to_save'], cur)} خلال {g['months']} شهر",
            f"**الادخار المطلوب شهريًا:** {fmt_money(g['required_monthly_saving'], cur)}",
            status,
        ]
        if not plan["feasible"] and plan["months_needed_at_proposed_saving"]:
            goal_lines.append(f"بادخار {fmt_money(plan['proposed_monthly_goal_saving'], cur)} شهريًا ستحتاج تقريبًا **{plan['months_needed_at_proposed_saving']} شهر**، أو تقليل مصاريفك بمقدار {fmt_money(plan['monthly_shortfall'], cur)} شهريًا.")
    else:
        status = "✅ The goal is achievable in the requested time." if plan["feasible"] else "⚠️ The goal is NOT achievable in the requested time with the current income."
        goal_lines = [
            f"**Goal:** {g['name']} — {fmt_money(g['still_to_save'], cur)} left to save in {g['months']} months",
            f"**Required monthly saving:** {fmt_money(g['required_monthly_saving'], cur)}",
            status,
        ]
        if not plan["feasible"] and plan["months_needed_at_proposed_saving"]:
            goal_lines.append(f"Saving {fmt_money(plan['proposed_monthly_goal_saving'], cur)} per month you would need about **{plan['months_needed_at_proposed_saving']} months**, or cut expenses by {fmt_money(plan['monthly_shortfall'], cur)} per month.")
    return "\n".join([head] + rows) + "\n\n" + "\n\n".join(goal_lines)


def template_advice(plan: dict, lang: str) -> str:
    """Safe advice used when the LLM is unavailable or its advice fails the grounding check."""
    cur = plan["currency"]
    big = "، ".join(plan["largest_expenses"]) if lang == "ar" else ", ".join(plan["largest_expenses"])
    if lang == "ar":
        tips = [f"1) راجع أكبر بنود مصاريفك ({big}) وحاول تخفيض أحدها ولو بنسبة بسيطة."]
        if plan["feasible"]:
            tips.append(f"2) حوّل {fmt_money(plan['proposed_monthly_goal_saving'], cur)} لحساب ادخار منفصل أول ما يوصل الراتب.")
        else:
            tips.append(f"2) فكّر في تمديد مدة الهدف إلى {plan['months_needed_at_proposed_saving'] or 'مدة أطول'} شهر أو تقليل مبلغ الهدف.")
        tips.append("3) سجّل مصاريفك المرنة أسبوعيًا حتى لا تتجاوز المبلغ المخصص.")
        tips.append("هذه تقديرات تعليمية وليست استشارة مالية متخصصة.")
    else:
        tips = [f"1) Review your largest expenses ({big}) and try to reduce one of them, even slightly."]
        if plan["feasible"]:
            tips.append(f"2) Move {fmt_money(plan['proposed_monthly_goal_saving'], cur)} to a separate savings account as soon as you get paid.")
        else:
            tips.append(f"2) Consider extending the goal to {plan['months_needed_at_proposed_saving'] or 'a longer period'} months or lowering the target amount.")
        tips.append("3) Track your flexible spending weekly so you stay within the budget.")
        tips.append("This is an educational estimate, not professional financial advice.")
    return "\n".join(tips)
