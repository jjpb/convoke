import pytest

from convoke.settings import ModelSettings, load_model_settings, load_tasks_api_key

VARIABLES = [
    "CONVOKE_MODEL_PROVIDER",
    "CONVOKE_MODEL",
    "CONVOKE_TEMPERATURE",
    "OLLAMA_HOST",
]


def test_reads_values_from_environment(monkeypatch):
    monkeypatch.setenv("CONVOKE_MODEL_PROVIDER", "ollama")
    monkeypatch.setenv("CONVOKE_MODEL", "llama3.2")
    monkeypatch.setenv("CONVOKE_TEMPERATURE", "0.7")
    monkeypatch.setenv("OLLAMA_HOST", "http://example:1234")

    assert load_model_settings() == ModelSettings(
        provider="ollama", model="llama3.2", temperature=0.7, host="http://example:1234"
    )


def test_temperature_is_a_float_not_a_string(monkeypatch):
    monkeypatch.setenv("CONVOKE_TEMPERATURE", "1")

    assert isinstance(load_model_settings().temperature, float)


def test_uses_defaults_when_variables_are_missing(monkeypatch):
    for name in VARIABLES:
        monkeypatch.delenv(name, raising=False)

    assert load_model_settings() == ModelSettings(
        provider="ollama", model="qwen3", temperature=0.0, host="http://localhost:11434"
    )


def test_reads_tasks_api_key_from_environment(monkeypatch):
    monkeypatch.setenv("CONVOKE_TASKS_API_KEY", "secret-123")

    assert load_tasks_api_key() == "secret-123"


def test_missing_tasks_api_key_raises(monkeypatch):
    monkeypatch.delenv("CONVOKE_TASKS_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="not set"):
        load_tasks_api_key()


def test_empty_tasks_api_key_raises(monkeypatch):
    monkeypatch.setenv("CONVOKE_TASKS_API_KEY", "")

    with pytest.raises(RuntimeError, match="not set"):
        load_tasks_api_key()
