"""
Level 1 — terminal test harness.

Chat with the bot directly in your terminal, no HTTP server needed.
This is the fastest feedback loop for tuning intents and responses.

Run:
    cd AI_chat_bot
    python test_terminal.py
"""

import sys
from pathlib import Path

# Make the bot/ folder importable.
sys.path.insert(0, str(Path(__file__).resolve().parent / "bot"))

from analyzer import detect_intent        # noqa: E402
from responder import build_reply          # noqa: E402
from db import search_products, backend_name  # noqa: E402


BANNER = f"""
════════════════════════════════════════════════
  🤖  Abona AI Bot — Terminal Tester
  DB backend: {backend_name()}
  Type 'exit' or Ctrl+C to quit.
  Try:
    hello
    @abona gift under ฿1500
    what is your return policy?
    show me popular items
    I need something cheap
════════════════════════════════════════════════
"""


def chat_once(message: str) -> None:
    intent_result = detect_intent(message)
    products      = search_products(intent_result)
    payload       = build_reply(intent_result, products)

    print(f"\n[debug] intent={intent_result['intent']}  "
          f"budget={intent_result['budget']}  "
          f"matched={intent_result['matched']}")
    print("\nBot:")
    print(payload["reply"])
    print()


def main() -> None:
    print(BANNER)
    while True:
        try:
            msg = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return
        if not msg:
            continue
        if msg.lower() in {"exit", "quit", ":q"}:
            print("Bye!")
            return
        chat_once(msg)


if __name__ == "__main__":
    main()
