"""Runs the scripted multi-turn test cases against the REAL chatbot + LLM.

Usage (from the project root):
    python evaluation/run_tests.py                # uses LLM settings from .env
    python evaluation/run_tests.py --only T1 T3   # run selected tests

Outputs:
    evaluation/test_results.csv           - one row per test (for the report table)
    evaluation/test_turn_checks.csv       - every individual check per turn
    evaluation/transcripts/<ID>.md        - full conversation transcripts
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import config  # noqa: E402
from dialogue import BudgetChatbot  # noqa: E402
from llm_client import OpenAICompatibleLLM, get_llm  # noqa: E402

EVAL_DIR = ROOT / "evaluation"
MISSING = object()


def get_path(bot, reply, path):
    """Resolve 'state.expenses.food', 'plan.feasible', 'reply.debug.intent' ..."""
    head, *rest = path.split(".")
    if head == "reply" and rest and rest[0] == "has_notice":
        return bool(reply.notices)
    obj = {"state": bot.state.to_dict(), "plan": bot.plan, "reply": {"debug": reply.debug, "text": reply.text}}[head]
    for key in rest:
        if isinstance(obj, dict):
            obj = obj.get(key, None)
        else:
            return None
    return obj


def run_check(bot, reply, path, expected):
    if path == "reply.contains_any":
        text = reply.text + " ".join(reply.notices)
        ok = any(e.lower() in text.lower() for e in expected)
        return ok, f"text contains one of {expected}" if ok else f"none of {expected} in reply"
    actual = get_path(bot, reply, path)
    if isinstance(expected, list) and isinstance(actual, list):
        ok = all(e in actual for e in expected)
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool) and isinstance(actual, (int, float)):
        ok = abs(actual - expected) < 0.01
    else:
        ok = actual == expected
    return ok, f"{path}: expected {expected!r}, got {actual!r}"


def summarize_state(bot):
    s = bot.state
    parts = [f"income={s.income}", f"expenses={s.expenses}", f"goal={s.goal_name}/{s.goal_amount}/{s.goal_months}m",
             f"stage={s.stage}"]
    if bot.plan:
        parts.append(f"plan.feasible={bot.plan['feasible']}, required/month={bot.plan['goal']['required_monthly_saving']},"
                     f" months_needed={bot.plan['months_needed_at_proposed_saving']}")
    if bot.advice:
        parts.append(f"advice_source={bot.advice['source']}")
    return "; ".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--prompt", default=config.PROMPT_VERSION)
    ap.add_argument("--suffix", default="", help="added to output file names, e.g. _rule")
    args = ap.parse_args()

    cases = json.loads((EVAL_DIR / "test_cases.json").read_text(encoding="utf-8"))
    if args.only:
        cases = [c for c in cases if c["id"] in args.only]
    (EVAL_DIR / "transcripts").mkdir(exist_ok=True)

    llm = get_llm()
    summary_rows, check_rows = [], []
    for case in cases:
        if case.get("broken_llm"):
            case_llm = OpenAICompatibleLLM("http://127.0.0.1:1/v1", "x", "unreachable-model")
        else:
            case_llm = llm
        bot = BudgetChatbot(llm=case_llm, prompt_version=args.prompt)
        lang = "en" if any(ch.isascii() and ch.isalpha() for ch in case["turns"][0]["user"]) and \
            not any("؀" <= ch <= "ۿ" for ch in case["turns"][0]["user"]) else "ar"
        welcome = bot.welcome(lang)
        md = [f"# {case['id']} – {case['category']}", "", f"**Scenario:** {case['scenario']}", "",
              f"**Expected:** {case['expected']}", "", f"**LLM:** `{case_llm.name}` · prompt `{args.prompt}`", "",
              f"**BOT:** {welcome.text}", ""]
        failed, latencies, total_checks = [], [], 0
        print(f"\n=== {case['id']} ({case['category']}) ===")
        for i, turn in enumerate(case["turns"], 1):
            start = time.time()
            reply = bot.handle(turn["user"])
            latency = round(time.time() - start, 1)
            latencies.append(latency)
            md += [f"---\n**USER (turn {i}):** `{turn['user']}`", ""]
            for n in reply.notices:
                md += [f"> {n}", ""]
            md += [f"**BOT:** {reply.text}", "",
                   f"<sub>NLU source: {reply.debug.get('nlu_source')} · intent: {reply.debug.get('intent')} · "
                   f"stage: {bot.state.stage} · {latency}s</sub>", "",
                   "<details><summary>Raw NLU JSON</summary>\n\n```json\n"
                   + json.dumps(reply.debug.get("raw_nlu"), ensure_ascii=False) + "\n```\n</details>", ""]
            for path, expected in turn["checks"].items():
                total_checks += 1
                ok, detail = run_check(bot, reply, path, expected)
                check_rows.append({"test_id": case["id"], "turn": i, "user_input": turn["user"], "check": path,
                                   "expected": json.dumps(expected, ensure_ascii=False), "result": "PASS" if ok else "FAIL",
                                   "detail": detail})
                if not ok:
                    failed.append(f"turn {i}: {detail}")
            print(f"  turn {i} ({latency}s): {turn['user'][:50]!r} -> intent={reply.debug.get('intent')} "
                  f"src={reply.debug.get('nlu_source')}")
        verdict = "PASS" if not failed else "FAIL"
        reason = (f"All {total_checks} checks passed." if not failed
                  else f"{len(failed)}/{total_checks} checks failed: " + " | ".join(failed))
        md += ["---", f"## Result: **{verdict}**", "", reason, "", f"Final state: {summarize_state(bot)}"]
        (EVAL_DIR / "transcripts" / f"{case['id']}{args.suffix}.md").write_text("\n".join(md), encoding="utf-8")
        summary_rows.append({
            "Test ID": case["id"], "Category": case["category"], "Scenario / Input": case["scenario"],
            "Turns": len(case["turns"]), "Expected behavior": case["expected"],
            "Actual behavior": summarize_state(bot), "Pass / Fail": verdict, "Reason": reason,
            "LLM": case_llm.name, "Prompt": args.prompt,
            "Avg latency (s)": round(sum(latencies) / len(latencies), 1),
        })
        print(f"  -> {verdict}: {reason}")

    suffix = args.suffix or ("" if args.prompt == "v2" else f"_{args.prompt}")
    with open(EVAL_DIR / f"test_results{suffix}.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)
    with open(EVAL_DIR / f"test_turn_checks{suffix}.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(check_rows[0].keys()))
        w.writeheader()
        w.writerows(check_rows)
    print("\nSaved results to evaluation/")


if __name__ == "__main__":
    main()
