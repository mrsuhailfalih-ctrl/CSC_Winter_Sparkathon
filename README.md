# NEXUS DEEP — Hackathon Finder

NEXUS DEEP is a web app that helps students discover hackathons based on their interests, age, schedule, and preferred format.

Built with Python and Flask, it uses Serper to search for relevant events, removes many generic roundup pages, and highlights dates that need manual verification. The result is a clean, responsive experience that helps students find opportunities to learn, build, and collaborate.

> This repository contains the active Flask + Serper implementation. Experimental and legacy files may remain, but the instructions below describe the app being submitted.

## What you can do

- Search using topics or technologies you enjoy.
- Choose an age range and preferred event dates.
- Filter for online or in-person events.
- Add a location for local events.
- Open official event pages from the displayed results.
- Identify which results have uncertain or missing date information.

## How it works

1. The browser sends the form values to a Flask API endpoint.
2. Flask validates the input and creates a focused search query.
3. Serper searches Google and returns candidate event pages.
4. The result filter removes obvious broad roundups and filters clear date mismatches.
5. The browser displays links and snippets while clearly labeling unverified dates.

Event information can be incomplete or outdated. Users should always verify eligibility, dates, fees, registration details, and location on the organizer’s official page.

## Run locally

### Requirements

- Python 3.10 or newer
- A Serper API key from [serper.dev](https://serper.dev)

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and add your own private key:

```dotenv
SERPER_API_KEY=your_private_key_here
PORT=3000
```

Keep `.env` out of GitHub and never include an API key in screenshots, issue posts, or demo videos. If a key is exposed, revoke it and create a replacement.

### Start the app

```bash
python app.py
```

Visit [http://127.0.0.1:3000](http://127.0.0.1:3000).

For a production-style local process:

```bash
gunicorn --bind 0.0.0.0:3000 app:app
```

## Testing

Tests mock external API responses, so they do not require a live Serper key:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the unit test suite automatically for pushes and pull requests.

## Project structure

```text
app.py                  Flask application and API endpoints
templates/index.html    Responsive search interface
utils/serper_search.py  Serper API integration
utils/search_filter.py  Result and date filtering
tests/                  Unit tests
.env.example            Safe environment template
requirements.txt        Python dependencies
```

## Deployment

Any Python host that supports Flask or WSGI can run this app. Add `SERPER_API_KEY` as a secret in the hosting provider’s environment settings, then use:

```bash
gunicorn --bind 0.0.0.0:$PORT app:app
```

Free hosting plans may sleep or restrict network requests. A working local instance is not a publicly hosted website; add a live URL to a competition submission only after deploying and testing it.

## Competition submission

See [`docs/competition-submission.md`](docs/competition-submission.md) for suggested pitch text and a demo checklist.

Always use the official CSC Winter Sparkathon Devpost rules and submission form to confirm the final deadline, required fields, and age or guardian requirements.

## Limitations

- Live results depend on Serper availability and API quota.
- Search snippets can be incomplete or outdated.
- Date filtering is a useful signal, not proof of an official event schedule.
- Serper should be used for discovery, not as the final source of truth.

## License

Licensed under the MIT License. See [`LICENSE`](LICENSE).
