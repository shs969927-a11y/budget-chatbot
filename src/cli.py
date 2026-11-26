"""Interactive command-line interface.

Run:  python src/cli.py          (type 'exit' to quit, '/state' to print the state,
                                   '/export' to print the plan JSON)
"""
import sys

from dialogue import BudgetChatbot

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main():
    bot = BudgetChatbot()
    print(f"[LLM backend: {bot.llm.name} | prompt {bot.prompt_version}]")
    first = bot.welcome()
    for n in first.notices:
        print(n)
    print("\nBOT:", first.text)
    while True:
        try:
            msg = input("\nYOU: ")
        except (EOFError, KeyboardInterrupt):
            break
        if msg.strip().lower() in ("exit", "quit", "خروج"):
            break
        if msg.strip() == "/state":
            print(bot.state.to_dict())
            continue
        if msg.strip() == "/export":
            print(bot.export())
            continue
        reply = bot.handle(msg)
        for n in reply.notices:
            print(n)
        print("\nBOT:", reply.text)


if __name__ == "__main__":
    main()
