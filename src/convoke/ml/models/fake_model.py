from dataclasses import dataclass

from convoke.models.message import Message
from convoke.models.model_reply import ModelReply


@dataclass
class FakeCall:
    instruction: str
    messages: list[Message]


class FakeModel:
    def __init__(self, replies: list[ModelReply]) -> None:
        self._replies = list(replies)
        self.calls: list[FakeCall] = []

    def send_message(self, instruction: str, messages: list[Message]) -> ModelReply:
        self.calls.append(FakeCall(instruction=instruction, messages=list(messages)))
        if not self._replies:
            raise RuntimeError(
                f"FakeModel ran out of scripted replies after {len(self.calls) - 1} call(s)"
            )
        return self._replies.pop(0)
