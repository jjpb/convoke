from dataclasses import dataclass, field

from convoke.models.tool_call import ToolCall


@dataclass
class ModelReply:
    content: str | None = None
    token_sent: int | None = None
    token_received: int | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)
