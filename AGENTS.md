# AGENTS.md

## Cursor Cloud specific instructions

This is a Python DevOps-Expert chatbot that talks to a **local Ollama server** running
the `llama3.2` model. There are two front-ends, both importing the same logic:
`Chatbot.py` (CLI) and `app.py` (Gradio web UI on port `5000`).

Standard commands live in `README.md` (setup/run), `requirements*.txt` (deps) and the
`Jenkinsfile` (lint/test/build). Notes below are only the non-obvious caveats.

### Python env
- Dependencies are installed into a project-local virtualenv at `.venv` (gitignored,
  persists in the VM snapshot). Activate with `source .venv/bin/activate` before running
  anything. The update script refreshes it on startup.

### Ollama (required to actually run either front-end)
- Ollama is pre-installed in the snapshot and the `llama3.2` model is already pulled.
  `systemd` is **not** available, so the service is not auto-started: run
  `ollama serve` yourself (e.g. in a background tmux session) before launching the app.
  Verify with `curl -s http://127.0.0.1:11434/api/version`.
- Ollama is intentionally **pinned to v0.6.8**. The newest Ollama uses an AMX CPU
  backend that **segfaults** during model warm-up on this virtualized CPU (the CPU
  advertises `amx_*` flags but AMX TILE execution faults). Do not upgrade Ollama here
  unless you re-verify the model can actually generate a reply. Reinstall a pinned
  version with: `curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.6.8 sh`.

### Tests
- Run tests with `python -m pytest`, **not** bare `pytest`. `tests/test_app.py` does
  `import app`, which only resolves when the repo root is on `sys.path`; `python -m`
  adds the cwd, bare `pytest` adds `tests/` instead and fails with `ModuleNotFoundError`.
- Tests stub out `ollama`/`gradio`, so they run fully offline without a model server.

### Lint
- `flake8 . --exclude=.venv` (matching the Jenkinsfile selectors). Exclude `.venv` or it
  will scan the virtualenv.

### Running the apps
- Web UI: `python app.py` → http://127.0.0.1:5000 (`PORT` / `SERVER_NAME` env override).
- CLI: `python Chatbot.py`.
