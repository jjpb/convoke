from convoke.ml.models.chat_model import ChatModel
from convoke.ml.models.ollama_model import OllamaModel
from convoke.settings import ModelSettings

def build_chat_model(settings: ModelSettings) -> ChatModel:
    if settings.provider == "ollama":
        return OllamaModel(
            model=settings.model, 
            temperature=settings.temperature, 
            host=settings.host
        )

    raise ValueError (f"Unknown Model provider: {settings.provider}")