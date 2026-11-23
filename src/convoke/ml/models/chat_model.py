from typing import Protocol

from convoke.models.message import Message
from convoke.models.model_reply import ModelReply


class ChatModel(Protocol):
    def send_message(
        self, 
        instruction: str,
        messages: list[Message]
    ) -> ModelReply: ...