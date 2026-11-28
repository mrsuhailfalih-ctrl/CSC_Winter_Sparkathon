from __future__ import annotations

import os
from datetime import date

from flask import Flask, jsonify, render_template, request

from utils.luna_search import luna_is_configured, search_with_luna
from utils.search_filter import filter_search_results
from utils.serper_search import search_with_serper, serper_is_configured

app = Flask(__name__)


@app.get("/")
def index():
    return render_template(
        "index.html",
        luna_configured=luna_is_configured(),
        serper_configured=serper_is_configured(),
    )


@app.get("/api/config")
def api_config():
    return jsonify({
        "luna_configured": luna_is_configured(),
        "serper_configured": serper_is_configured(),
    })


@app.post("/api/search")
def api_search():
    payload = request.get_json(silent=True) or {}

    interests = str(payload.get("interests", "")).strip()
    details = str(payload.get("details", "")).strip()
    event_format = str(payload.get("event_format", "Any"))
    location = str(payload.get("location", "")).strip()

    try:
        age = int(payload.get("age", 18))
    except (TypeError, ValueError):
        age = 18

    if not interests and not details:
        return jsonify({"error": "Enter at least one interest or preference.", "results": []}), 400

    try:
        start_date = date.fromisoformat(str(payload.get("start_date", "")))
        end_date = date.fromisoformat(str(payload.get("end_date", "")))
    except ValueError:
        return jsonify({"error": "Choose a valid start and end date.", "results": []}), 400

    if start_date > end_date:
        return jsonify({"error": "The earliest date must be on or before the latest date.", "results": []}), 400
    if event_format == "In-person" and not location:
        return jsonify({"error": "Enter a location for in-person events.", "results": []}), 400

    args = {
        "age": age,
        "event_format": event_format,
        "location": location,
    }

    if luna_is_configured():
        result = search_with_luna(interests, details, start_date, end_date, **args)
        provider = "GPT web search"
        if result.get("error") and serper_is_configured():
            fallback = search_with_serper(interests, details, start_date, end_date, **args)
            fallback["search_provider"] = "Serper fallback"
            fallback["fallback_message"] = result["error"]
            result = fallback
            provider = "Serper fallback"
    elif serper_is_configured():
        result = search_with_serper(interests, details, start_date, end_date, **args)
        provider = "Serper"
    else:
        return jsonify({
            "error": "No search provider is configured. Add LUNA_API_KEY or SERPER_API_KEY.",
            "results": [],
        }), 503

    if result.get("error"):
        return jsonify(result), 502

    raw_results = result.get("results", [])
    events = filter_search_results(raw_results, start_date, end_date)

    return jsonify({
        "error": None,
        "provider": provider,
        "query": result.get("query", ""),
        "fallback_message": result.get("fallback_message"),
        "raw_count": len(raw_results),
        "filtered_count": len(raw_results) - len(events),
        "results": events,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "3000")), debug=False)
