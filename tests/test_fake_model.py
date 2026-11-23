import pytest

from convoke.ml.models.chat_model import ChatModel
from convoke.ml.models.fake_model import FakeModel
from convoke.models.message import Message
from convoke.models.model_reply import ModelReply
from convoke.models.tool_call import ToolCall


def test_returns_scripted_replies_in_order():
    model = FakeModel([ModelReply(content="first"), ModelReply(content="second")])

    assert model.send_message("x", []).content == "first"
    assert model.send_message("x", []).content == "second"


def test_can_script_a_tool_call():
    call = ToolCall(name="list_tasks", arguments={"status": "open"})
    model = FakeModel([ModelReply(tool_calls=[call])])

    assert model.send_message("x", []).tool_calls == [call]


def test_records_what_it_was_sent():
    model = FakeModel([ModelReply(content="ok")])
    messages = [Message("user", "hello")]

    model.send_message("be brief", messages)

    assert len(model.calls) == 1
    assert model.calls[0].instruction == "be brief"
    assert model.calls[0].messages == [Message("user", "hello")]


def test_record_is_not_changed_when_history_grows_later():
    model = FakeModel([ModelReply(content="ok")])
    history = [Message("user", "hello")]

    model.send_message("x", history)
    history.append(Message("assistant", "ok"))

    assert len(model.calls[0].messages) == 1


def test_fails_loudly_when_out_of_replies():
    model = FakeModel([])

    with pytest.raises(RuntimeError, match="ran out of scripted replies"):
        model.send_message("x", [])


def test_can_be_used_wherever_a_chat_model_is_expected():
    def ask(model: ChatModel) -> str | None:
        return model.send_message("x", [Message("user", "hi")]).content

    assert ask(FakeModel([ModelReply(content="hi back")])) == "hi back"
