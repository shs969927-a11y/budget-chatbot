"""Dialogue manager: the task-oriented conversation flow (Track C).

Pipeline for every user turn
    input validation -> NLU (LLM JSON / fallback) -> validation -> state update
    -> dialogue policy (ask missing / confirm / build plan / recalc) -> response

Stages
    collecting  : ask for missing required slots one at a time
    confirming  : show a summary; user confirms or corrects
    done        : plan generated; further corrections recalculate the plan
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

import config
from advice import generate_advice
from budget_engine import compute_plan
from llm_client import BaseLLM, LLMError, NoLLM, get_llm
from nlg import (ask_for, describe_changes, describe_errors, field_name,
                 plan_markdown, state_summary, t)
from nlu import CONFIRM_KW, _has, llm_extract, rule_extract
from state import BudgetState, validate_extraction
from text_utils import detect_language, fmt_money, normalize_digits


@dataclass
class BotReply:
    text: str
    plan: dict | None = None
    advice: dict | None = None
    notices: list = field(default_factory=list)
    debug: dict = field(default_factory=dict)


class BudgetChatbot:
    def __init__(self, llm: BaseLLM | None = None, prompt_version: str | None = None):
        self.startup_error = None
        if llm is None:
            try:
                llm = get_llm()
            except LLMError as exc:
                self.startup_error = str(exc)
                llm = NoLLM()
        self.llm = llm
        self.prompt_version = prompt_version or config.PROMPT_VERSION
        self.reset()

    # ------------------------------------------------------------------
    def reset(self, lang: str = "ar"):
        self.state = BudgetState(lang=lang)
        self.plan = None
        self.advice = None
        self.last_question = t("ask_income", lang)
        self.log: list[dict] = []

    def welcome(self, lang: str = "ar") -> BotReply:
        notices = []
        if self.startup_error:
            notices.append(t("llm_failed", lang, err=self.startup_error))
        return BotReply(text=t("welcome", lang), notices=notices)

    def export(self) -> str:
        return json.dumps({"collected": self.state.to_dict(), "plan": self.plan,
                           "advice": self.advice}, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------------
    def handle(self, message: str) -> BotReply:
        lang = self.state.lang
        msg = (message or "").strip()
        # ---- 1. input validation --------------------------------------
        if not msg:
            return BotReply(text=t("empty", lang), debug={"rejected": "empty"})
        if len(msg) > config.MAX_MESSAGE_CHARS:
            return BotReply(text=t("too_long", lang, n=config.MAX_MESSAGE_CHARS), debug={"rejected": "too_long"})

        lang = detect_language(msg, default=lang)
        self.state.lang = lang
        self.state.turns += 1
        notices: list[str] = []

        # ---- 2. NLU -----------------------------------------------------
        current_slot = (self.state.missing_slots() or [None])[0] if self.state.stage == "collecting" else None
        try:
            raw, _ = llm_extract(self.llm, msg, self.state.summary_for_llm(), self.last_question, self.prompt_version)
            source = "llm"
        except LLMError as exc:
            raw = rule_extract(msg, current_slot)
            source = "rule_fallback"
            if not isinstance(self.llm, NoLLM):
                notices.append(t("llm_failed", lang, err=str(exc)[:80]))

        # ---- 3. validation + state update --------------------------------
        updates, intent, errors = validate_extraction(raw)
        if intent == "restart":
            self.reset(lang)
            reply = BotReply(text=t("restart", lang) + "\n" + t("ask_income", lang), notices=notices)
            self._log(msg, reply, raw, source, intent, updates, errors)
            return reply

        changes = self.state.apply(updates)
        parts: list[str] = []
        if errors:
            parts.append(describe_errors(errors, lang))
        if changes:
            parts.append(describe_changes(changes, self.state.currency, lang))
        if intent == "off_topic" and not changes:
            parts.append(t("off_topic", lang))
        if self.state.income and self.state.expenses and any(c[1].startswith("expenses") or c[1] == "income" for c in changes):
            total = sum(self.state.expenses.values())
            if total > self.state.income:
                parts.append(t("expenses_exceed", lang, exp=fmt_money(total, self.state.currency),
                               inc=fmt_money(self.state.income, self.state.currency)))

        is_confirm = intent == "confirm" or (not changes and not errors and _has(normalize_digits(msg).lower(), CONFIRM_KW))

        # ---- 4. dialogue policy ----------------------------------------------
        plan = advice = None
        stage = self.state.stage

        if stage == "done":
            if changes and self.state.is_complete():
                plan, advice = self._build_plan(lang)
                parts.append(t("plan_updated", lang))
                parts.append(plan_markdown(plan, lang))
                parts.append("💡 " + advice["text"])
            elif changes:  # e.g. a required value became invalid/removed
                self.state.stage = "collecting"
            if self.state.stage == "done":
                parts.append(t("done_hint", lang))
                return self._finish(msg, parts, notices, raw, source, intent, updates, errors, plan, advice)

        if self.state.stage == "confirming":
            if is_confirm and self.state.is_complete() and not self.state.unclear:
                plan, advice = self._build_plan(lang)
                self.state.stage = "done"
                parts.append(plan_markdown(plan, lang))
                parts.append("💡 " + advice["text"])
                parts.append(t("done_hint", lang))
                return self._finish(msg, parts, notices, raw, source, intent, updates, errors, plan, advice)
            if intent == "deny" and not changes:
                parts.append(t("deny", lang))
                self.last_question = t("deny", lang)
                return self._finish(msg, parts, notices, raw, source, intent, updates, errors)
            if not self.state.is_complete():
                self.state.stage = "collecting"

        # collecting (or confirming with changes -> show summary again)
        if self.state.unclear:
            question = t("ask_unclear", lang, field=field_name(self.state.unclear[0], lang))
            if self.state.unclear[0] in self.state.missing_slots():
                question += "\n" + ask_for(self.state.unclear[0], lang)
            parts.append(question)
            self.last_question = question
        elif self.state.missing_slots():
            nxt = self.state.missing_slots()[0]
            if not changes and not errors and intent in ("question", "greeting", "provide_info", "confirm", "deny"):
                if intent in ("question", "greeting"):
                    parts.append(t("question", lang))
                elif not parts:
                    parts.append(t("nothing_found", lang))
            parts.append(ask_for(nxt, lang))
            self.last_question = ask_for(nxt, lang)
        else:
            self.state.stage = "confirming"
            parts.append(t("confirm_intro", lang) + "\n" + state_summary(self.state, lang))
            parts.append(t("confirm_ask", lang))
            self.last_question = t("confirm_ask", lang)

        return self._finish(msg, parts, notices, raw, source, intent, updates, errors)

    # ------------------------------------------------------------------
    def _build_plan(self, lang):
        plan = compute_plan(self.state, lang)
        advice = generate_advice(self.llm, plan, lang, self.prompt_version)
        self.plan, self.advice = plan, advice
        return plan, advice

    def _finish(self, msg, parts, notices, raw, source, intent, updates, errors, plan=None, advice=None):
        reply = BotReply(text="\n\n".join(p for p in parts if p), plan=plan, advice=advice, notices=notices,
                         debug={"nlu_source": source, "intent": intent, "raw_nlu": raw,
                                "validated_updates": updates, "errors": errors, "stage": self.state.stage})
        self._log(msg, reply, raw, source, intent, updates, errors)
        return reply

    def _log(self, msg, reply, raw, source, intent, updates, errors):
        self.log.append({"user": msg, "bot": reply.text, "notices": reply.notices, "nlu_source": source,
                         "intent": intent, "raw_nlu": raw, "validated_updates": updates,
                         "errors": errors, "stage_after": self.state.stage})
