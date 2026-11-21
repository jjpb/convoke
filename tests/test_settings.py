from askit.settings import ModelSettings, load_model_settings

VARIABLES = ["ASKIT_MODEL_PROVIDER", "ASKIT_MODEL", "ASKIT_TEMPERATURE", "OLLAMA_HOST"]


def test_reads_values_from_environment(monkeypatch):
    monkeypatch.setenv("ASKIT_MODEL_PROVIDER", "ollama")
    monkeypatch.setenv("ASKIT_MODEL", "llama3.2")
    monkeypatch.setenv("ASKIT_TEMPERATURE", "0.7")
    monkeypatch.setenv("OLLAMA_HOST", "http://example:1234")

    assert load_model_settings() == ModelSettings(
        provider="ollama", model="llama3.2", temperature=0.7, host="http://example:1234"
    )


def test_temperature_is_a_float_not_a_string(monkeypatch):
    monkeypatch.setenv("ASKIT_TEMPERATURE", "1")

    assert isinstance(load_model_settings().temperature, float)


def test_uses_defaults_when_variables_are_missing(monkeypatch):
    for name in VARIABLES:
        monkeypatch.delenv(name, raising=False)

    assert load_model_settings() == ModelSettings(
        provider="ollama", model="qwen3", temperature=0.0, host="http://localhost:11434"
    )
