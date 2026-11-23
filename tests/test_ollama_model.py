from types import SimpleNamespace

from convoke.ml.models.ollama_model import (
    OllamaModel,
    from_ollama_response,
    to_ollama_messages,
)
from convoke.models.message import Message
from convoke.models.model_reply import ModelReply
from convoke.models.tool_call import ToolCall


def test_to_ollama_messages_puts_instruction_first_as_system():
    messages = [
        Message("user", "this is a message to you")
    ]

    result = to_ollama_messages("this is an instruction", messages=messages)

    assert result == [
        {"role": "system", "content": "this is an instruction"},
        {"role": "user", "content": "this is a message to you"}
    ]


def test_to_ollama_messages_with_no_messages_sends_only_the_instruction():
    assert to_ollama_messages("be brief", []) == [
        {"role": "system", "content": "be brief"}
    ]


def test_to_ollama_messages_keeps_history_order():
    history = [
        Message("user", "I'm learning about AI agents."),
        Message("assistant", "Want a study plan?"),
        Message("user", "Yes, 30 minutes a day."),
    ]

    result = to_ollama_messages("be brief", history)

    assert [m["role"] for m in result] == ["system", "user", "assistant", "user"]
    assert result[-1]["content"] == "Yes, 30 minutes a day."


def ollama_response(content="", tool_calls=None, prompt_eval_count=10, eval_count=5):
    return SimpleNamespace(
        message=SimpleNamespace(content=content, tool_calls=tool_calls),
        prompt_eval_count=prompt_eval_count,
        eval_count=eval_count,
    )


def test_from_ollama_response_copies_text_and_token_counts():
    reply = from_ollama_response(
        ollama_response(content="Drink water.", prompt_eval_count=42, eval_count=7)
    )

    assert reply == ModelReply(content="Drink water.", token_sent=42, token_received=7)


def test_from_ollama_response_converts_tool_calls():
    call = SimpleNamespace(
        function=SimpleNamespace(name="get_task", arguments={"task_id": 3})
    )

    reply = from_ollama_response(ollama_response(tool_calls=[call]))

    assert reply.tool_calls == [ToolCall(name="get_task", arguments={"task_id": 3})]


def test_send_message_passes_model_and_temperature_to_ollama():
    sent = {}

    class StubClient:
        def chat(self, **kwargs):
            sent.update(kwargs)
            return ollama_response(content="Hi!")

    model = OllamaModel(model="qwen3", temperature=0.2, host="http://localhost:11434")
    model._client = StubClient()

    reply = model.send_message("be brief", [Message("user", "hello")])

    assert reply.content == "Hi!"
    assert sent["model"] == "qwen3"
    assert sent["options"] == {"temperature": 0.2}
    assert sent["messages"][0] == {"role": "system", "content": "be brief"}
