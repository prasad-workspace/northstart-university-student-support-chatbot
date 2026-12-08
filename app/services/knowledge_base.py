import json
from pathlib import Path
from typing import Any


# Resolve the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Knowledge base directory
KNOWLEDGE_BASE_DIR = PROJECT_ROOT / "knowledge_base"


def load_json(filename: str, folder: str = "json") -> Any:
    """
    Load and return JSON data from the knowledge base.
    """

    file_path = KNOWLEDGE_BASE_DIR / folder / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Knowledge base file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_text(filename: str, folder: str = "documents") -> str:
    """
    Load and return text content from the knowledge base.
    """

    file_path = KNOWLEDGE_BASE_DIR / folder / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Knowledge base file not found: {file_path}"
        )

    return file_path.read_text(encoding="utf-8")

