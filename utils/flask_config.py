from __future__ import annotations

import os
from typing import Any


def _setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value:
        return value
    return default


def luna_is_configured() -> bool:
    return bool(_setting("LUNA_API_KEY").strip())


def serper_is_configured() -> bool:
    return bool(_setting("SERPER_API_KEY").strip())
