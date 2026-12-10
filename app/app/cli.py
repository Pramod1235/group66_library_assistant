"""Local chat interface. Run with: python -m app.cli"""

from .conversation import reply
from .database import seed_demo


def main():
    seed_demo()
    print("Community library assistant. Type 'quit' to exit or 'reset' to clear a request.")
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if message.lower() in {"quit", "exit"}:
            break
        print("Assistant:", reply("local-demo", message))


if __name__ == "__main__":
    main()
