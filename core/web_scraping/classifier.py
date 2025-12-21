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
