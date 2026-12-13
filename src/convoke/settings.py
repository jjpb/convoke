import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSettings:
    provider: str
    model: str
    temperature: float
    host: str


def load_model_settings() -> ModelSettings:
    return ModelSettings(
        provider=os.getenv("CONVOKE_MODEL_PROVIDER", "ollama"),
        model=os.getenv("CONVOKE_MODEL", "qwen3"),
        temperature=float(os.getenv("CONVOKE_TEMPERATURE", "0")),
        host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
    )


def load_tasks_api_key() -> str:
    api_key = os.getenv("CONVOKE_TASKS_API_KEY")

    if not api_key:
        raise RuntimeError("API Key is not set")

    return api_key
