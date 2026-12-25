"""Real handler tests: import the actual handlers and drive them with a
fake Telegram message. External services (DB, Gemini) are replaced at the
handler module boundary, so the handler logic itself is what runs."""
import asyncio
import os
import sys
from types import SimpleNamespace

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app.handlers.ai_chat as ai_chat  # noqa: E402
import app.services.gemini_ai_service as gemini_service  # noqa: E402
from app.handlers.start import start_command  # noqa: E402


class FakeMessage:
    def __init__(self, text="/start", user_id=42):
        self.text = text
        self.from_user = SimpleNamespace(id=user_id, first_name="TestUser")
        self.replies = []

    async def reply(self, text):
        self.replies.append(text)


def test_start_command_replies_with_greeting():
    message = FakeMessage()
    asyncio.run(start_command(message))
    assert len(message.replies) == 1
    assert "Hello" in message.replies[0]


def test_build_prompt_includes_history_and_new_message():
    prompt = ai_chat.build_prompt("What is RAG?", "User: hi\nBot: hello\n")
    assert "What is RAG?" in prompt
    assert "User: hi" in prompt


def test_handle_user_message_uses_history_saves_and_replies(monkeypatch):
    history = [SimpleNamespace(user_msg="hi", ai_msg="hello there")]
    monkeypatch.setattr(ai_chat, "get_recent_conversations", lambda uid: history)
    captured = {}

    def fake_gemini(prompt):
        captured["prompt"] = prompt
        return "Here is your answer."

    monkeypatch.setattr(ai_chat, "get_gemini_response", fake_gemini)
    saved = []
    monkeypatch.setattr(
        ai_chat, "save_conversation",
        lambda uid, user_msg, ai_msg: saved.append((uid, user_msg, ai_msg)),
    )

    message = FakeMessage(text="Tell me a joke.", user_id=7)
    asyncio.run(ai_chat.handle_user_message(message))

    assert message.replies == ["Here is your answer."]
    assert "User: hi" in captured["prompt"]
    assert "Tell me a joke." in captured["prompt"]
    assert saved == [(7, "Tell me a joke.", "Here is your answer.")]


def test_handle_user_message_ignores_non_text(monkeypatch):
    def boom(uid):
        raise AssertionError("DB must not be touched for non-text messages")

    monkeypatch.setattr(ai_chat, "get_recent_conversations", boom)
    message = FakeMessage(text=None)
    asyncio.run(ai_chat.handle_user_message(message))
    assert message.replies == []


def test_gemini_response_without_api_key_is_clear(monkeypatch):
    monkeypatch.setattr(gemini_service, "GEMINI_API_KEY", None)
    assert "not configured" in gemini_service.get_gemini_response("hello")
