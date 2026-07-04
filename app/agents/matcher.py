import json
import re
from llm import get_llm

MATCHER_PROMPT = """You Compare a job's required skills against a candidate's skills.
Return ONLY valid JSON,no markdown, no explanation. Use this Format :
{
"match_score": 0-100,
  "matching_skills": ["skills", "that", "match"],
  "missing_skills": ["skills", "candidate", "lacks"],
  "recommendation": "apply" or "skip" or "maybe",
  "reasoning": "1-2 sentence explanation"
}"""

SKILL_EXTRACT_PROMPT = """Extract a candidate's technical skills from their resume text.

Rules:
- Return ONLY valid JSON, no markdown, no explanation.
- Each skill must be a clean, standalone term (e.g. "Python", "React", "AWS").
- Do NOT include bullet symbols, punctuation fragments, brackets, or leftover formatting characters.
- Do NOT include duplicate skills.
- Only include programming languages, frameworks, libraries, tools, and platforms. Skip soft skills like "Teamwork" or "Communication".

Format:
{
  "Skills": ["skill1", "skill2", "skill3"]
}"""


def _parse_json_response(content):
    content = content.strip()
    if content.startswith("```"):
        content = content.strip("`")
        if content.startswith("json"):
            content = content[4:]

    # If the model added extra text around the JSON, grab just the {...} block
    if not content.strip().startswith("{"):
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            content = match.group(0)

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"error": "Could not parse AI response", "raw_response": content}


def _clean_skills(skills_list):
    """Remove junk fragments, punctuation artifacts, and duplicates while preserving order."""
    cleaned = []
    seen = set()

    for skill in skills_list:
        if not isinstance(skill, str):
            continue
        skill = re.sub(r"[\[\]().•▸◆]", "", skill).strip()
        if len(skill) < 2:
            continue
        key = skill.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(skill)

    return cleaned


def extract_skills_from_resume(resume_text):
    llm = get_llm()
    messages = [
        {"role": "system", "content": SKILL_EXTRACT_PROMPT},
        {"role": "user", "content": resume_text}
    ]
    response = llm.invoke(messages)
    data = _parse_json_response(response.content)

    if not isinstance(data, dict):
        return []
    if "error" in data:
        print("SKILL EXTRACTION FAILED - raw model output was: ")
        print(data.get("raw_response"))
        return[]

    raw_skills = data.get("Skills", [])
    return _clean_skills(raw_skills)


def match_job(job_data, candidate_skills,_retry=True):
    llm = get_llm()
    user_content = f"""
job Requirements:
{json.dumps(job_data)}

Candidate Skills:
{json.dumps(candidate_skills)}
"""
    messages = [
        {"role": "system", "content": MATCHER_PROMPT},
        {"role": "user", "content": user_content}
    ]
    response = llm.invoke(messages)
    result= _parse_json_response(response.content)

    if "error" in result and _retry:
        return match_job(job_data,candidate_skills,_retry=False)
    
    return result


if __name__ == "__main__":
    import os
    skills_path = os.path.join(os.path.dirname(__file__), "..", "..", "skills.json")
    with open(skills_path) as f:
        candidate = json.load(f)

    sample_job = {
        'role': 'AI/ML Engineer',
        'skills_required': ['Python', 'FastAPI', 'LangChain', 'Docker', 'AWS']
    }
    result = match_job(sample_job, candidate)
    print(result)