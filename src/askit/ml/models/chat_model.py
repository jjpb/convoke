from typing import Protocol

from askit.models.message import Message
from askit.models.model_reply import ModelReply


class ChatModel(Protocol):
    def send_message(
        self, 
        instruction: str,
        messages: list[Message]
    ) -> ModelReply: ...