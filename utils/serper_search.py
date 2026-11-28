"""Deprecated Serper integration. Search now uses GPT Luna web search only."""

from typing import Any


def serper_is_configured() -> bool:
    return False


def search_with_serper(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {
        "results": [],
        "error": "Serper has been removed. Configure LUNA_API_KEY to use GPT web search.",
    }
