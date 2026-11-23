import ast
from pathlib import Path

PROVIDER_SDKS = {"ollama", "openai", "anthropic"}
ADAPTERS = {"ml/models/ollama_model.py"}
SRC = Path(__file__).resolve().parents[1] / "src" / "convoke"


def top_level_imports(path: Path) -> set[str]:
    names = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def test_only_adapters_import_a_provider_sdk():
    offenders = [
        f"{path.relative_to(SRC)} imports {sdk}"
        for path in sorted(SRC.rglob("*.py"))
        if path.relative_to(SRC).as_posix() not in ADAPTERS
        for sdk in top_level_imports(path) & PROVIDER_SDKS
    ]

    assert offenders == []


def test_the_check_really_sees_the_ollama_adapter():
    assert "ollama" in top_level_imports(SRC / "ml/models/ollama_model.py")
