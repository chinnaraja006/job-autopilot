import json
import re
from llm import get_llm

EXTRACTOR_PROMPT = """You extract structured info from job postings.
Do not explain your reasoning. Do not think out loud. Output ONLY the JSON object, starting with { and nothing before it.
Return ONLY valid JSON, no markdown, no explanation. Use this format:

{
    "company": "string or null",
    "role": "string or null",
    "salary": "string or null",
    "location": "string or null",
    "experience_required": "string or null",
    "skills_required": ["list", "of", "skills"]
}"""


def _parse_json_response(content):
    content = content.strip()
    if content.startswith("```"):
        content = content.strip("`")
        if content.startswith("json"):
            content = content[4:]

    if not content.strip().startswith("{"):
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            content = match.group(0)

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"error": "could not parse AI response", "raw_response": content}


def extract_job_info(raw_text):
    llm = get_llm()

    messages = [
        {"role": "system", "content": EXTRACTOR_PROMPT},
        {"role": "user", "content": raw_text}
    ]

    response = llm.invoke(messages)
    return _parse_json_response(response.content)


if __name__ == "__main__":
    from scraper import fetch_job_text
    url = "https://internshala.com/job/detail/project-manager-job-in-rewari-at-good-earth-construction1782803083?referral=homepage"
    raw_text = fetch_job_text(url)
    result = extract_job_info(raw_text)
    print(result)