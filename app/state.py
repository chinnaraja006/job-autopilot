import json
import os

SKILLS_PATH = os.path.join(os.path.dirname(__file__), "..", "skills.json")

with open(SKILLS_PATH) as f:
    _default_skills = json.load(f)

_current_candidate = _default_skills


def get_candidate_skills():
    return _current_candidate


def set_candidate_skills(skills_list, name=None):
    global _current_candidate
    _current_candidate = {
        "name": name or _current_candidate.get("name"),
        "role_target": _current_candidate.get("role_target"),
        "Skills": skills_list,
        "experience_years": _current_candidate.get("experience_years"),
        "education": _current_candidate.get("education"),
    }
    return _current_candidate