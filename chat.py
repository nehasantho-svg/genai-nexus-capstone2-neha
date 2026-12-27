"""Interactive CLI chat interface for the Veldra Incident Response Agent."""

from __future__ import annotations

import argparse
import uuid

from agent.core import respond


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Chat interactively with the Veldra Incident Response Agent."
    )
    parser.add_argument(
        "--user",
        required=True,
        help="Employee ID of the person sending messages (for example E1042).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    user = args.user.strip().upper()
    session_id = f"chat-{user}-{uuid.uuid4().hex[:8]}"

    print(f"Veldra Incident Response Agent (user: {user}, session: {session_id})")
    print("Type 'exit' or 'quit' to end the chat.\n")

    while True:
        try:
            message = input(f"{user}> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not message:
            continue
        if message.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break

        try:
            reply = respond(session_id, user, message)
            print(f"\nAgent>\n{reply}\n")
        except Exception as exc:
            print(f"\nError: {exc}\n")


if __name__ == "__main__":
    main()
