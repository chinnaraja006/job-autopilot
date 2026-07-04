from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from scraper import fetch_job_text
from agents.extractor import extract_job_info
from agents.legitimacy_checker import check_legitimacy
from agents.matcher import match_job
from agents.drafter import draft_email
from agents.resume_upload import router as resume_router
import state

app = FastAPI(title="Job Application Autopilot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resume_router)


class AnalyzeRequest(BaseModel):
    url: str


@app.get("/")
def home():
    return {"message": "Autopilot is running"}


@app.get("/current-candidate")
def current_candidate():
    return state.get_candidate_skills()


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    raw_text = fetch_job_text(req.url)

    if not raw_text or len(raw_text.strip()) < 100:
        return {"error": "Could not extract content from URL. Try a different job posting link."}

    candidate_skills = state.get_candidate_skills()  

    job_data = extract_job_info(raw_text)
    legitimacy = check_legitimacy(job_data)
    match = match_job(job_data, candidate_skills)
    email = draft_email(job_data, match, candidate_skills)

    return {
        "job_data": job_data,
        "legitimacy": legitimacy,
        "match": match,
        "email": email
    }
@app.get("/search-jobs")
def search_jobs(role: str, max_results: int = 8):
    from scraper import search_adzuna_jobs

    adzuna_candidates = search_adzuna_jobs(role, results=max_results)
    candidate_skills = state.get_candidate_skills()
    results = []

    for j in adzuna_candidates:
        job_data = {
            "company": j["company"],
            "role": j["title"],
            "salary": f"{j['salary_min']} - {j['salary_max']}" if j.get("salary_min") else None,
            "location": j["location"],
            "experience_required": None,
            "skills_required": [],
            "description": j.get("description")
        }

        legitimacy = check_legitimacy(job_data)
        match = match_job(job_data, candidate_skills)

        results.append({
            "source": "adzuna",
            "url": j["url"],
            "job_data": job_data,
            "legitimacy": legitimacy,
            "match": match
        })

    results.sort(key=lambda r: r["match"].get("match_score", 0), reverse=True)
    return {"count": len(results), "results": results}