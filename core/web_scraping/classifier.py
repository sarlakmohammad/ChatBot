# web_scraping/classifier.py
from urllib.parse import urlparse

def classify_page(url: str, title: str, text: str) -> str:
    u = url.lower()
    t = (title or "").lower()
    c = text.lower()

    if any(k in u for k in ["about", "company"]):
        return "company_info"

    if any(k in u for k in ["blog", "news", "article"]):
        return "blog"

    if any(k in u for k in ["contact", "support"]):
        return "contact"

    if any(k in c for k in ["policy", "privacy", "terms"]):
        return "policies"

    return "general"


def classify_page_manual(url: str) -> str:
    u = url.lower()

    if any(k in u for k in ["help", "remote-office", "self-service-portal"]):
        return "guide_and_help"

    if any(k in u for k in ["learn"]):
        return "practical_training"

    if any(k in u for k in ["sla"]):
        return "IT_service_scheduling"

    if any(k in u for k in ["it-structure"]):
        return "IT_team_structure"

    return "general"