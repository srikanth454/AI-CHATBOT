"""
DevOps Expert AI Chatbot — powered by a local LLM (Llama 3.2 via Ollama).

Runs entirely on your machine. No API keys, no data leaves your computer.

Usage:
    python Chatbot.py

Requirements:
    1. Install Ollama:        https://ollama.com/download
    2. Pull the model:        ollama pull llama3.2
    3. Install dependencies:  pip install -r requirements.txt
"""

from __future__ import annotations

import sys

try:
    import ollama
except ImportError:
    sys.exit(
        "The 'ollama' package is not installed.\n"
        "Install it with:  pip install -r requirements.txt"
    )


MODEL = "llama3.2"

SYSTEM_PROMPT = "You are DevOps Expert answering the Users question"


def check_model(model: str) -> None:
    """Verify Ollama is running and the requested model is available."""
    try:
        available = [m.model for m in ollama.list().models]
    except Exception as exc:  # connection refused, etc.
        sys.exit(
            f"Could not connect to Ollama: {exc}\n"
            "Make sure Ollama is installed and running (https://ollama.com/download)."
        )

    # Model names may be stored as 'llama3.2:latest'.
    if not any(name == model or name.startswith(f"{model}:") for name in available):
        sys.exit(
            f"Model '{model}' is not installed.\n"
            f"Pull it first with:  ollama pull {model}"
        )


def main() -> None:
    check_model(MODEL)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    print("=" * 60)
    print("  DevOps Expert Chatbot  (local Llama 3.2)")
    print("  Type 'exit', 'quit', or Ctrl+C to leave.")
    print("  Type 'reset' to clear the conversation.")
    print("=" * 60)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        lowered = user_input.lower()
        if lowered in {"exit", "quit"}:
            print("Goodbye!")
            break
        if lowered == "reset":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            print("Conversation reset.")
            continue

        messages.append({"role": "user", "content": user_input})

        print("\nDevOps Expert: ", end="", flush=True)
        reply_parts: list[str] = []
        try:
            for chunk in ollama.chat(model=MODEL, messages=messages, stream=True):
                token = chunk["message"]["content"]
                reply_parts.append(token)
                print(token, end="", flush=True)
            print()
        except KeyboardInterrupt:
            print("\n[interrupted]")
            continue
        except Exception as exc:
            print(f"\n[error talking to the model: {exc}]")
            messages.pop()  # drop the user turn that failed
            continue

        messages.append({"role": "assistant", "content": "".join(reply_parts)})


if __name__ == "__main__":
    main()
