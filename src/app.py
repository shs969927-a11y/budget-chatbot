"""Streamlit web interface for the Personal Budget Planner Chatbot.

Run:  streamlit run src/app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import os  # noqa: E402

import streamlit as st  # noqa: E402

# On Streamlit Community Cloud the API key is stored in "Secrets", not in a .env file.
# Copy top-level secrets into environment variables BEFORE config.py is imported.
try:
    for _k, _v in st.secrets.items():
        if isinstance(_v, (str, int, float)) and _k not in os.environ:
            os.environ[_k] = str(_v)
except Exception:  # no secrets file locally -> .env is used instead
    pass

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402

import config  # noqa: E402
from categories import label  # noqa: E402
from dialogue import BudgetChatbot  # noqa: E402
from nlg import ITEM_LABELS  # noqa: E402
from text_utils import fmt_money  # noqa: E402

st.set_page_config(page_title="Budget Planner Chatbot", page_icon="💰", layout="wide")
st.markdown(
    """<style>
    .stChatMessage p, .stChatMessage li, .stChatMessage td {unicode-bidi: plaintext; text-align: start;}
    </style>""",
    unsafe_allow_html=True,
)


def new_session(lang="ar", version=None):
    bot = BudgetChatbot(prompt_version=version or config.PROMPT_VERSION)
    st.session_state.bot = bot
    first = bot.welcome(lang)
    st.session_state.messages = [{"role": "assistant", "content": first.text, "notices": first.notices}]
    st.session_state.last_debug = None


if "bot" not in st.session_state:
    new_session()

bot: BudgetChatbot = st.session_state.bot

# ----------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("⚙️ Session")
    st.caption(f"LLM backend: `{bot.llm.name}`")
    version = st.radio("Extraction prompt", ["v2", "v1"], index=0 if bot.prompt_version == "v2" else 1,
                       horizontal=True, help="v1 = initial prompt, v2 = improved prompt (see report)")
    lang = st.radio("Welcome language", ["ar", "en"], horizontal=True)
    if st.button("🔄 New conversation", width="stretch") or version != bot.prompt_version:
        new_session(lang, version)
        st.rerun()

    st.divider()
    st.subheader("📋 Collected information")
    s = bot.state
    lg = s.lang
    st.write(("✅" if s.income else "⬜") + f" Income: {fmt_money(s.income, s.currency) if s.income else '—'}")
    st.write(("✅" if s.expenses else "⬜") + f" Expenses: {len(s.expenses)} item(s)")
    for k, v in s.expenses.items():
        st.caption(f"• {label(k, 'en')}: {fmt_money(v, s.currency)}")
    st.write(("✅" if s.goal_amount else "⬜") + f" Goal amount: {fmt_money(s.goal_amount, s.currency) if s.goal_amount else '—'}"
             + (f" ({s.goal_name})" if s.goal_name else ""))
    st.write(("✅" if s.goal_months else "⬜") + f" Goal months: {s.goal_months or '—'}")
    if s.current_savings:
        st.write(f"➕ Already saved: {fmt_money(s.current_savings, s.currency)}")
    st.info(f"Stage: **{s.stage}**  ·  Turns: {s.turns}")

    if st.session_state.last_debug:
        with st.expander("🔍 Last NLU output (LLM JSON)"):
            st.json(st.session_state.last_debug)

    if bot.plan:
        st.download_button("⬇️ Download plan (JSON)", bot.export(), file_name="budget_plan.json",
                           mime="application/json", width="stretch")

# ----------------------------------------------------------------- main
st.title("💰 Personal Budget Planner Chatbot")
st.caption("CS4509 – Track C: Task-Oriented Chatbot · educational tool, not financial advice")

chat_col, plan_col = st.columns([3, 2]) if bot.plan else (st.container(), None)

with chat_col:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            for n in m.get("notices", []):
                st.warning(n)
            st.markdown(m["content"])

if plan_col is not None:
    with plan_col:
        p = bot.plan
        st.subheader("📊 Budget distribution")
        alloc = pd.DataFrame([{"Item": ITEM_LABELS[a["item"]]["en"], "Amount": a["amount"]}
                              for a in p["allocation"] if a["amount"] > 0 and a["item"] != "monthly_deficit"])
        if not alloc.empty:
            fig = px.pie(alloc, names="Item", values="Amount", hole=0.45)
            fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300)
            st.plotly_chart(fig, width="stretch")
        exp = pd.DataFrame([{"Category": label(k, "en"), "Amount": v} for k, v in bot.state.expenses.items()])
        if not exp.empty:
            fig2 = px.bar(exp.sort_values("Amount"), x="Amount", y="Category", orientation="h")
            fig2.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=260)
            st.plotly_chart(fig2, width="stretch")
        c1, c2 = st.columns(2)
        c1.metric("Required / month", fmt_money(p["goal"]["required_monthly_saving"], p["currency"]))
        c2.metric("Feasible", "Yes ✅" if p["feasible"] else "No ⚠️")
        if bot.advice:
            st.caption(f"Advice source: {bot.advice['source']}")

prompt = st.chat_input("اكتب رسالتك... / Type your message...")
if prompt is not None:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.spinner("Thinking..."):
        try:
            reply = bot.handle(prompt)
            st.session_state.messages.append({"role": "assistant", "content": reply.text, "notices": reply.notices})
            st.session_state.last_debug = reply.debug
        except Exception as exc:  # last-resort safety net: never crash the UI
            st.session_state.messages.append({"role": "assistant",
                                              "content": f"❌ Unexpected error: {type(exc).__name__}: {exc}"})
    st.rerun()
