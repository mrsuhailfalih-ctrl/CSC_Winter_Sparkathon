from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import requests
from dotenv import dotenv_values

SERPER_SEARCH_URL = "https://google.serper.dev/search"
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def _setting(name: str, default: str = "") -> str:
    """Read an environment setting, falling back to this project's .env file."""
    value = os.getenv(name, "").strip()
    if value:
        return value
    # dotenv_values is only needed when the process environment has no value.
    return str(dotenv_values(_ENV_FILE).get(name) or default)


def serper_is_configured() -> bool:
    return bool(_setting("SERPER_API_KEY").strip())


def search_with_serper(
    interests: str,
    details: str,
    start_date: Any,
    end_date: Any,
    *,
    age: int | None = None,
    event_format: str = "Any",
    location: str = "",
) -> dict[str, Any]:
    """Search Google results through Serper with event-focused query terms."""
    api_key = _setting("SERPER_API_KEY").strip()
    if not api_key:
        return {
            "results": [],
            "error": "Serper is not configured. Add SERPER_API_KEY to the .env file beside app.py or to your host's environment secrets.",
        }

    parts = ["upcoming individual hackathon event", interests.strip(), details.strip()]
    if start_date and end_date:
        parts.append(f"event dates between {start_date} and {end_date}")
    if age is not None:
        parts.append(f"eligibility for age {age}")
    if event_format == "Online":
        parts.append("online virtual remote")
    elif event_format == "In-person":
        parts.append("in-person onsite")
    if location.strip() and event_format != "Online":
        parts.append(f"near {location.strip()}")
    parts.extend(("official event registration deadline", "exclude past events and hackathon lists"))
    query = " ".join(part for part in parts if part)

    try:
        response = requests.post(
            SERPER_SEARCH_URL,
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            json={"q": query, "num": 20},
            timeout=(5, 30),
        )
        response.raise_for_status()
        payload = response.json()
        organic = payload.get("organic", [])
        if not isinstance(organic, list):
            return {"results": [], "error": "Serper returned an unexpected results format."}
        return {"results": organic, "error": None, "query": query}
    except requests.RequestException as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        if status in {401, 403}:
            message = "Serper rejected the API key. Check that SERPER_API_KEY is a valid, active Serper key."
        elif status == 429:
            message = "Serper request limit reached. Check your account quota and try again later."
        else:
            message = "Could not reach Serper. Check your API key, account quota, and network connection."
        return {"results": [], "error": message}
    except (ValueError, AttributeError):
        return {"results": [], "error": "Serper returned invalid JSON or an unexpected response."}
