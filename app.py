"""
DevOps Expert AI Chatbot — Gradio web UI.

Runs locally on top of Ollama + Llama 3.2. No API keys, no data leaves your machine.

Usage:
    python app.py

Then open the URL it prints (default: http://127.0.0.1:7860).

Requirements:
    1. Install Ollama:        https://ollama.com/download
    2. Pull the model:        ollama pull llama3.2
    3. Install dependencies:  pip install -r requirements.txt
"""

from __future__ import annotations

import os

import gradio as gr
import ollama

MODEL = "llama3.2"
SYSTEM_PROMPT = "You are DevOps Expert answering the Users question"

# Host/port the web server binds to. 0.0.0.0 makes it reachable from outside
# the container; override with the PORT env var if needed.
SERVER_NAME = os.getenv("SERVER_NAME", "0.0.0.0")
SERVER_PORT = int(os.getenv("PORT", "5000"))


def chat(message: str, history: list[dict]):
    """Stream the assistant's reply token-by-token to the Gradio chat."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})

    reply = ""
    try:
        for chunk in ollama.chat(model=MODEL, messages=messages, stream=True):
            reply += chunk["message"]["content"]
            yield reply
    except Exception as exc:
        yield (
            f"⚠️ Error talking to the model: {exc}\n\n"
            f"- Make sure Ollama is running (https://ollama.com/download)\n"
            f"- Pull the model with: `ollama pull {MODEL}`"
        )


demo = gr.ChatInterface(
    fn=chat,
    title="🛠️ DevOps Expert Chatbot",
    description="Powered by a local **Llama 3.2** model running on Ollama.",
    examples=[
        "What is a Dockerfile?",
        "Explain a CI/CD pipeline.",
        "How do I roll back a Kubernetes deployment?",
        "Write a Terraform snippet for an AWS S3 bucket.",
    ],
)


if __name__ == "__main__":
    demo.launch(server_name=SERVER_NAME, server_port=SERVER_PORT)
