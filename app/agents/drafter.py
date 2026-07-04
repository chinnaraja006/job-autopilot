import json
from  llm import get_llm
 
DRAFTER_PROMPT = """You write short, casual, human-sounding cold emails for job applications.
NOT formal. NOT corporate. Like a real person wrote it.
Return ONLY the email text, no subject line, no explanation.

Rules:
- Keep it under 150 words
- Mention the specific role and company name
- Highlight 2-3 matching skills naturally
- End with a simple call to action
- Sound confident but not desperate
- No "I hope this email finds you well" type openers
- No "Dear Sir/Madam" — use "Hi" or "Hello"
"""

def draft_email(job_data,match_data,candidate_skills):
    llm = get_llm()

    user_content=f"""
Company: {job_data.get('company')}
Role: {job_data.get('role')}
Matching Skills: {match_data.get('matching_skills')}
Missing Skills: {match_data.get('missing_skills')}
Match Score: {match_data.get('match_score')}
Candidate Name: {candidate_skills.get('name')}
"""
    
    messages =[
        {"role": "system","content": DRAFTER_PROMPT},
        {"role": "user","content": user_content
        }
    ]
    response =llm.invoke(messages)
    return response.content.strip()

if __name__=="__main__":
    with open("/Users/apple/job-autopilot/skills.json") as f:
        candidate = json.load(f)

        job_data ={
            'company': 'Astraalis AI',
            'role': 'AI/ML Engineer',

        }

        match_data = {
            'match_score': 80,
            'matching_skills': ['Python', 'LangChain', 'FastAPI'],
            'missing_skills': ['Docker']
        }
        
        result = draft_email(job_data,match_data, candidate)
        print(result)
