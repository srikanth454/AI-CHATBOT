# DevOps Expert Chatbot (Local Llama 3.2)

A command-line AI chatbot that runs **Llama 3.2 locally** on your machine using
[Ollama](https://ollama.com). It is configured with the system prompt:

> You are DevOps Expert answering the Users question

Everything runs offline — no API keys and no data leaves your computer.

## Setup

### 1. Install Ollama
Download and install from <https://ollama.com/download>, then make sure it is
running (it runs as a background service after install).

### 2. Pull the Llama 3.2 model
```bash
ollama pull llama3.2
```

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

## Run

```bash
python Chatbot.py
```

## Usage

- Type your question and press **Enter** to chat.
- Responses are **streamed** token-by-token.
- The bot remembers the conversation context within a session.
- Commands:
  - `reset` — clear the conversation history
  - `exit` / `quit` — leave the chatbot

## Customizing

- **Change the model:** edit the `MODEL` variable in `Chatbot.py`
  (e.g. `"llama3.2:1b"` for a smaller/faster model).
- **Change the persona:** edit the `SYSTEM_PROMPT` variable in `Chatbot.py`.
```
