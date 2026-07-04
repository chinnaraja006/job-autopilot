# Job Application Autopilot

A multi-agent system that automates the tedious parts of job hunting: screening postings for legitimacy, matching them against a candidate's actual resume, and drafting outreach — so you can spend less time filtering fake listings and more time applying to real ones.

Built solo, as a fresher navigating the Indian tech job market with no professional network — the legitimacy checker exists because I got tired of manually spotting scam listings myself.

## What it does

- **Resume upload** (.pdf / .docx) → extracts skills automatically using an LLM, no hardcoded profile required
- **Job search** via the [Adzuna API](https://developer.adzuna.com/) — official, legitimate job aggregator, not scraped
- **Single-URL analysis** — paste any job posting link for a full breakdown
- **Legitimacy scoring** — flags red flags like unrealistic salaries, vague company info, upfront payment requests
- **Skill matching** — compares job requirements against the candidate's actual extracted skills, with a match score and reasoning
- **Drafted outreach email** — auto-generated based on the match

## Tech stack

- **Backend:** FastAPI, LangChain
- **LLM:** OpenRouter (configurable — built and tested against a free-tier model)
- **Parsing:** python-docx, pdfplumber, BeautifulSoup
- **Job data:** Adzuna API
- **Frontend:** Vanilla HTML/CSS/JS (no framework) — single-file, no build step

## Why Adzuna and not scraping LinkedIn/Naukri/Indeed

I evaluated all four platforms before building anything. LinkedIn, Naukri, and Indeed all explicitly disallow automated scraping in their `robots.txt` and/or Terms of Service. Rather than build around that, I used Adzuna's official public API, which is built for exactly this use case and aggregates listings from many sources anyway.

## Running locally

```bash
git clone https://github.com/chinnaraja006/job-autopilot.git
cd job-autopilot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # then fill in your own keys
cd app
uvicorn main:app --reload
```

Open `autopilot_ui.html` in your browser (double-click it, or drag into a tab) while the server is running.

### Required environment variables (`.env`)

```
OPENROUTER_API_KEY=
OPENROUTER_MODEL=
ADZUNA_APP_ID=
ADZUNA_APP_KEY=
```

- Get an OpenRouter key + pick a model at [openrouter.ai](https://openrouter.ai)
- Get free Adzuna API credentials at [developer.adzuna.com](https://developer.adzuna.com)

## Known limitations

- **Free-tier LLM rate limits** — the free OpenRouter model used during development has daily and per-minute request caps. Search results can take a while to generate and may occasionally fail to parse; there's a basic retry mechanism, but it isn't foolproof.
- **In-memory candidate state** — the "active candidate profile" (from resume upload) is stored in memory and resets on server restart. It's also shared across all users of a running instance — fine for a solo demo, not yet built for multi-user production use.
- **Resume-derived profile is skills-only** — uploading a resume currently overrides the extracted *skills*, but name/target role/experience still come from the default profile. Full profile extraction from resume text is a planned next step.
- **LinkedIn/Naukri/Indeed are intentionally not integrated** — see above.

## Architecture

```
app/
├── agents/
│   ├── extractor.py           # parses raw job posting text into structured fields
│   ├── legitimacy_checker.py  # scores scam-likelihood
│   ├── matcher.py             # compares job requirements vs candidate skills
│   ├── drafter.py             # generates outreach email
│   └── resume_upload.py       # resume parsing + skill extraction endpoint
├── llm.py                     # LLM client config
├── main.py                    # FastAPI app + routes
├── scraper.py                 # job text fetching + Adzuna API integration
└── state.py                   # shared in-memory candidate profile
```

## License

MIT