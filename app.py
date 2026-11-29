from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from utils.search_filter import filter_search_results
from utils.serper_search import search_with_serper, serper_is_configured

# Resolve .env relative to this file so launching Flask from another directory works.
load_dotenv(Path(__file__).resolve().with_name(".env"))
app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html", serper_configured=serper_is_configured())


@app.get("/api/config")
def api_config():
    return jsonify({"serper_configured": serper_is_configured()})


@app.post("/api/search")
def api_search():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Send search details as JSON.", "results": []}), 400

    interests = str(payload.get("interests", "")).strip()[:300]
    details = str(payload.get("details", "")).strip()[:500]
    event_format = str(payload.get("event_format", "Any"))
    location = str(payload.get("location", "")).strip()[:160]

    try:
        age = int(payload.get("age", 18))
    except (TypeError, ValueError):
        age = 18
    if not 5 <= age <= 100:
        return jsonify({"error": "Enter an age between 5 and 100.", "results": []}), 400

    if not interests and not details:
        return jsonify({"error": "Enter at least one interest or preference.", "results": []}), 400

    try:
        start_date = date.fromisoformat(str(payload.get("start_date", "")))
        end_date = date.fromisoformat(str(payload.get("end_date", "")))
    except ValueError:
        return jsonify({"error": "Choose a valid start and end date.", "results": []}), 400

    if start_date > end_date:
        return jsonify({"error": "The earliest date must be on or before the latest date.", "results": []}), 400
    if event_format not in {"Any", "Online", "In-person"}:
        return jsonify({"error": "Choose a valid event format.", "results": []}), 400
    if event_format == "In-person" and not location:
        return jsonify({"error": "Enter a location for in-person events.", "results": []}), 400
    if not serper_is_configured():
        return jsonify({"error": "Serper is not configured. Add SERPER_API_KEY to the .env file beside app.py or to your host's environment secrets.", "results": []}), 503

    result = search_with_serper(
        interests,
        details,
        start_date,
        end_date,
        age=age,
        event_format=event_format,
        location=location,
    )
    if result.get("error"):
        return jsonify({"error": result["error"], "results": []}), 502

    raw_results = result.get("results", [])
    events = filter_search_results(raw_results, start_date, end_date)
    return jsonify({
        "error": None,
        "provider": "Serper (Google Search results)",
        "query": result.get("query", ""),
        "raw_count": len(raw_results),
        "filtered_count": len(raw_results) - len(events),
        "results": events,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "3000")), debug=False)
