
from ollama import Client

from convoke.models.message import Message
from convoke.models.model_reply import ModelReply
from convoke.models.tool_call import ToolCall


class OllamaModel:
    def __init__(
        self,
        model: str,
        temperature: float,
        host: str
    ) -> None:
        self._client = Client(host=host)
        self._model = model
        self._temperature = temperature    

    def send_message(
            self, 
            instruction: str,
            messages: list[Message]
        ) -> ModelReply:

        response = self._client.chat(
            model=self._model,
            messages=to_ollama_messages(instruction, messages),
            options={"temperature": self._temperature}
        )

        return from_ollama_response(response)

def from_ollama_response(response) -> ModelReply:
    return ModelReply(
        content=response.message.content,
        token_sent=response.prompt_eval_count,
        token_received=response.eval_count,
        tool_calls=[
            ToolCall(name=call.function.name, arguments=dict(call.function.arguments))
            for call in response.message.tool_calls or []
        ],
    )

def to_ollama_messages(
    instruction: str, 
    messages: list[Message]) -> list[dict[str, str]]: 

    return [{"role": "system", "content": instruction}] + [
        {"role": m.role, "content": m.content} for m in messages
    ]