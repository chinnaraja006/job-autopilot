import requests
from bs4 import BeautifulSoup
import os

def fetch_job_text(url):
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")
    text = soup.get_text(separator="\n")
    return text


def search_apna_jobs(keyword, max_pages=3):
    keyword_words = [w.lower() for w in keyword.split() if len(w) > 2]
    results = []
    seen_urls = set()

    for page in range(1, max_pages + 1):
        url = f"https://apna.co/jobs?page={page}" if page > 1 else "https://apna.co/jobs"

        try:
            response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            response.encoding = "utf-8"
        except requests.RequestException:
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        job_links = soup.find_all("a", href=lambda h: h and "/job/" in h)

        for link in job_links:
            href = link.get("href")
            full_url = href if href.startswith("http") else f"https://apna.co{href}"

            if full_url in seen_urls:
                continue

            blob = link.get_text(separator=" ", strip=True).lower()

            if not keyword_words or any(w in blob for w in keyword_words):
                seen_urls.add(full_url)
                results.append({
                    "title_preview": link.get_text(strip=True)[:80],
                    "url": full_url
                })

    return results


def search_adzuna_jobs(role, results=10):
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")

    if not app_id or not app_key:
        return []

    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"
    params = {
        "app_id": app_id,
        "app_key": app_key,
        "results_per_page": results,
        "what": role,
        "content-type": "application/json"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        return []

    jobs = []
    for r in data.get("results", []):
        jobs.append({
            "title": r.get("title"),
            "company": (r.get("company") or {}).get("display_name"),
            "location": (r.get("location") or {}).get("display_name"),
            "salary_min": r.get("salary_min"),
            "salary_max": r.get("salary_max"),
            "url": r.get("redirect_url"),
            "description": r.get("description")
        })

    return jobs


if __name__ == "__main__":
    result = fetch_job_text("https://example.com")
    print(result)