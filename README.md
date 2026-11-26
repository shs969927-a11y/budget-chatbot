# 💰 Personal Budget Planner Chatbot

**CS4509 – Special Topics I: LLM Applications · Final Group Project**
**Track C – Task-Oriented Chatbot** · Umm Al-Qura University, Jamoum University College

Every member wrote and tested part of the code and wrote a small part of the report.

| Member | Student ID | Code | Report part |
|---|---|---|---|
| Student 1 name | 4xxxxxxx | Dialogue manager and state (`dialogue.py`, `state.py`) | Introduction |
| Student 2 name | 4xxxxxxx | LLM client, prompts, NLU (`llm_client.py`, `prompts.py`, `nlu.py`) | Prompt Engineering |
| Student 3 name | 4xxxxxxx | Budget engine, advice, web UI (`budget_engine.py`, `advice.py`, `app.py`) | Architecture & Implementation |
| Student 4 name | 4xxxxxxx | Templates, helpers, tests (`nlg.py`, `text_utils.py`, `evaluation/*.py`) | Testing & Responsible AI |

> ✏️ Replace the names, IDs and group number (also in the ZIP name `CS4509_GroupXX_Project.zip`).

## What it does
A bilingual (Arabic / English) multi-turn chatbot that helps a student or young employee build a monthly budget:

1. Collects **monthly income**, **essential expenses** (rent, food, transport, bills...), the **goal amount** and **goal deadline** across several turns (plus optional goal name and current savings).
2. Asks for missing information, asks for one exact number when the user is vague, and accepts **corrections, additions and removals** at any time without restarting.
3. Shows a summary and asks for confirmation.
4. Calculates a proposed budget (essentials · goal saving · emergency fund · flexible spending), checks whether the goal is feasible, and shows the **expense distribution** as a table, a pie chart and a downloadable JSON.
5. Adds three personalised tips written by the LLM, which are checked for invented numbers before they are shown.

## How it works (short)
`message → input validation → LLM extracts intent + slots as JSON (prompt v2) → Python validates values → dialogue state → policy (ask / confirm / plan / recalculate) → budget engine (Python math) → LLM advice (+ grounding check) → UI`

If the LLM is unreachable, the app shows a clear warning and uses a small rule-based backup parser. See `docs/architecture.png`.

## Project structure
```
README.md  requirements.txt  .env.example
src/
  app.py            Streamlit web interface
  cli.py            command-line interface
  dialogue.py       dialogue manager (flow, stages, policy)
  state.py          dialogue state (slots) + validation of LLM output
  nlu.py            LLM extraction + rule-based backup parser
  prompts.py        extraction & advice prompts (v1 initial, v2 improved)
  budget_engine.py  deterministic budget calculations
  advice.py         LLM advice + grounding / language checks
  nlg.py            Arabic/English response templates
  llm_client.py     Gemini / OpenAI-compatible (Ollama, llama.cpp, Groq) / none
  categories.py, text_utils.py, config.py
data/expense_categories.json   expense categories and keywords (AR/EN)
evaluation/
  test_cases.json              7 scripted multi-turn tests
  run_tests.py                 runs tests against the real LLM
  compare_prompts.py           v1 vs v2 prompt comparison on identical inputs
  test_results.csv             one row per test (used in the report)
  test_turn_checks.csv         every check per turn
  prompt_comparison_*.csv      prompt comparison results
  transcripts/*.md             full conversations from the final test run
  iteration1/                  results of the first test run (before fixes)
  *_rule_only.*                no-LLM baseline run
docs/architecture.png
report/technical_report.pdf
presentation/presentation.pdf (+ .pptx)
```

## Setup
Requires Python 3.10+.
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
```
Then choose **one** LLM backend in `.env` (none of them is paid):

**A) Local model with Ollama (what we used for testing, fully offline)**
```bash
# install Ollama from https://ollama.com, then:
ollama pull qwen2.5:3b
# .env:  LLM_PROVIDER=openai  OPENAI_BASE_URL=http://localhost:11434/v1  OPENAI_MODEL=qwen2.5:3b
```
**B) Google Gemini free tier** – create a key at Google AI Studio, then in `.env`:
`LLM_PROVIDER=gemini` and `GEMINI_API_KEY=...`

**C) No LLM (debug only)** – `LLM_PROVIDER=rule`

## Run
```bash
streamlit run src/app.py        # web app  → http://localhost:8501
python src/cli.py               # command line (/state, /export, exit)
```

## Put the bot online (public website link, free)
The bot is a web app (Streamlit). To get a public link such as `https://budget-planner-groupXX.streamlit.app`:
1. Get a free Gemini API key from Google AI Studio (https://aistudio.google.com/apikey).
2. Create a GitHub account and a new repository, and upload the contents of this folder
   (**do not** upload a `.env` file or any real key).
3. Go to https://share.streamlit.io, sign in with GitHub → **Create app** → choose the repository,
   branch `main`, main file path **`src/app.py`**.
4. Open **Advanced settings → Secrets** and paste:
   ```toml
   LLM_PROVIDER = "gemini"
   GEMINI_API_KEY = "paste-your-key-here"
   GEMINI_MODEL = "gemini-2.5-flash"
   ```
5. Click **Deploy**. After 2–3 minutes the site opens; share the link with the instructor.

`src/app.py` copies these secrets into environment variables automatically, so no code change is needed.
With Gemini each reply takes a few seconds instead of the 12–65 s of the local CPU model.

## Reproduce the evaluation
```bash
python evaluation/run_tests.py          # writes evaluation/test_results.csv + transcripts
python evaluation/compare_prompts.py    # writes evaluation/prompt_comparison_*.csv
LLM_PROVIDER=rule python evaluation/run_tests.py --suffix _rule_only   # no-LLM baseline
```
Results in this folder were produced with **Qwen2.5-3B-Instruct (Q4_K_M GGUF)** served locally by llama.cpp's OpenAI-compatible server, temperature 0, CPU only. Results with another model will differ slightly.

## Demo script (≈3 min)
1. `راتبي ١٢ ألف` → income captured, asks for expenses
2. `الإيجار ٣٥٠٠ والأكل ١٥٠٠ والمواصلات ٨٠٠` → three expenses captured
3. `أبغى أجمع ٢٠ ألف لسيارة` → asks for months (missing field)
4. `خلال سنة` → summary + confirmation
5. `لحظة، الإيجار ٤٠٠٠ مو ٣٥٠٠` → **correction** without restarting
6. `نعم` → budget table, chart and tips
7. `Which stocks should I buy?` → off-topic refusal · `My salary is -5000` → validation error

## Responsible use
Educational estimate only, not financial advice. No data is stored after the session ends. **Never put a real API key in any submitted file** – only `.env.example` with placeholders is included.

## Credits
Libraries: Streamlit, OpenAI Python SDK, google-genai, pandas, Plotly, llama.cpp / Ollama. Model: Qwen2.5-3B-Instruct (Alibaba Qwen team, Apache-2.0). AI assistants were used for help with coding and documentation; all members reviewed and tested the code.
