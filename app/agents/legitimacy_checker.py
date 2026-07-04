import json
import re
from llm import get_llm

LEGITIMACY_PROMPT = """You assess job postings for scam-likelihood based on the structured data given.
Do not explain your reasoning. Do not think out loud. Output ONLY the JSON object, starting with { and nothing before it.
Return ONLY valid JSON, no markdown, no explanation. Use this format:

{
    "risk_score":0-100,
    "risk_level":"low" or "medium" or "high",
    "red_flags":["list","of","specific","concerns"],
    "reasoning":"1-2 sentence explanation"
}
Common red flags to check for:
- Salary unrealistically high for experience level (e.g. 6+ LPA for 0 year freshers)
- Mentions of registration fee, deposit, or upfront payment
- Vague company details, generic company name
- Urgency/pressure language ("apply now or miss out", "limited seats")
- Requests for sensitive personal/financial info upfront
- Too-good-to-be-true work-from-home claims with high pay, low effort
"""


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
        return {"error": "Could not parse AI response", "raw_response": content}


def check_legitimacy(job_data, _retry=True):
    llm = get_llm()

    messages = [
        {"role": "system", "content": LEGITIMACY_PROMPT},
        {"role": "user", "content": json.dumps(job_data)}
    ]

    response = llm.invoke(messages)
    result =_parse_json_response(response.content)

    if "error" in result and _retry:
        return check_legitimacy(job_data,_retry=False)
    
    return result

if __name__ == "__main__":
    sample_job = {
        'company': 'Good Earth Construction',
        'role': 'Project Manager',
        'salary': '₹ 5,20,000 - 8,70,000',
        'location': 'Rewari',
        'experience_required': '1 year(s)',
        'skills_required': ['Construction Management', 'MS-Excel', 'Planning']
    }
    result = check_legitimacy(sample_job)
    print(result)