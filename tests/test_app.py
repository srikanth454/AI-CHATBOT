"""Smoke / end-to-end tests for the DevOps Expert Chatbot.

These tests mock the Ollama client so they run fully offline in CI
(no model server required).
"""

from __future__ import annotations

import sys
import types
from unittest import mock

import pytest


@pytest.fixture()
def app_module(monkeypatch):
    """Import app.py with a stubbed `ollama` and `gradio` so it works in CI."""
    # Stub ollama so importing app.py never needs a running model server.
    fake_ollama = types.ModuleType("ollama")

    def fake_chat(model, messages, stream=True):
        for token in ["Hello", " from", " DevOps", " Expert"]:
            yield {"message": {"content": token}}

    fake_ollama.chat = fake_chat
    monkeypatch.setitem(sys.modules, "ollama", fake_ollama)

    import importlib

    if "app" in sys.modules:
        del sys.modules["app"]
    module = importlib.import_module("app")
    return module


def test_app_imports_and_exposes_demo(app_module):
    assert hasattr(app_module, "demo")
    assert app_module.MODEL == "llama3.2"


def test_chat_streams_reply(app_module):
    chunks = list(app_module.chat("What is CI/CD?", history=[]))
    assert chunks, "chat() should yield at least one chunk"
    # Streaming accumulates, so the final chunk is the full reply.
    assert chunks[-1] == "Hello from DevOps Expert"


def test_chat_handles_model_error(app_module, monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("model offline")
        yield  # pragma: no cover

    monkeypatch.setattr(app_module.ollama, "chat", boom)
    out = list(app_module.chat("hi", history=[]))
    assert out and "Error" in out[-1]
