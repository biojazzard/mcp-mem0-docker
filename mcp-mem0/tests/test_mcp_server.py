pyproject.toml:
[tool.poetry]
name = "mcp-mem0"
version = "0.1.0"
description = ""
authors = []

[tool.poetry.dependencies]
python = "^3.8"
ollama = "^1.0.0"

[build-system]
requires = ["poetry-core>=1.0.0"]
build-backend = "poetry.core.masonry.api"

tests/test_mcp_server.py:
def test_hello_world():
    assert "hello" + " " + "world" == "hello world"