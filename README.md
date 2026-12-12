# AI Resume Analyzer

A small Flask web app that compares a resume against a job description and
reports a match score, matched/missing skills, keyword coverage, and
suggestions for closing the gap.

## Features

- Paste a resume and a job description (plain text) and get an instant report
- Match score (0–100) weighting skill coverage (70%) and keyword coverage (30%)
- Skill detection from a curated catalogue of ~40 skills with aliases
  (e.g. "PostgreSQL" counts as SQL, "k8s" counts as Kubernetes), matched on
  word boundaries so "going" never counts as the Go language
- Keyword extraction from the job post by frequency, stop words removed
- Matched vs. missing skills and keywords shown side by side
- Actionable suggestions based on the gaps found
- "Load sample" button to try it immediately
- JSON API endpoint (`POST /api/analyze`) alongside the web UI
- No external APIs, no API keys — everything runs locally, nothing is stored

## Tech stack

- **Backend:** Python 3.10+, Flask
- **Frontend:** HTML, CSS, vanilla JavaScript (fetch API)
- **Tests:** Python `unittest` (standard library)

## Setup and run

```bash
git clone https://github.com/ARTEMIST06/ai-resume-analyzer.git
cd ai-resume-analyzer
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

## Run the tests

The analysis core has no web dependencies, so tests need no Flask install:

```bash
python3 -m unittest discover -s tests -v
```

## API

```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"resume": "Python and Flask developer...",
       "job_description": "We need Python, Docker and AWS..."}'
```

Returns JSON with `score`, `matched_skills`, `missing_skills`,
`extra_skills`, `matched_keywords`, `missing_keywords`, and `suggestions`.

## Project structure

```
ai-resume-analyzer/
├── app.py               # Flask routes (UI + JSON API)
├── analyzer.py          # Pure-Python analysis core (skills, keywords, scoring)
├── templates/
│   └── index.html       # Single-page UI
├── static/
│   ├── style.css
│   └── app.js           # Fetch call + result rendering
├── tests/
│   └── test_analyzer.py # Unit tests for the core
└── requirements.txt
```

## Honest scope

This is keyword/skill matching, not a language model: it checks whether the
words a job post uses appear in your resume. It cannot judge the quality or
depth of your experience, parse PDF/DOCX files (paste plain text instead),
or guarantee anything about real applicant-tracking systems. The skill
catalogue is hand-curated and finite — niche tools may not be recognised.
It is best used as a quick gap-check before tailoring a resume by hand.
