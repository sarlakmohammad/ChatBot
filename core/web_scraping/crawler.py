# web_scraping/crawler.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

sites = [
    "https://thrive.dnaunion.com/meet-help/",
    "https://thrive.dnaunion.com/phone-help/",
    "https://thrive.dnaunion.com/change-password-help/",
    "https://thrive.dnaunion.com/signature-help/",
    "https://thrive.dnaunion.com/printer-help/",
    "https://thrive.dnaunion.com/fax-help/",
    "https://thrive.dnaunion.com/cache-help/",
    "https://thrive.dnaunion.com/share-folder-help/",
    "https://thrive.dnaunion.com/cloud-help/",
    "https://thrive.dnaunion.com/self-service-portal/",
    "https://thrive.dnaunion.com/username-help/",
    "https://thrive.dnaunion.com/vpn-help/",
    "https://thrive.dnaunion.com/remote-office/",
    "https://thrive.dnaunion.com/learn/",
    "https://thrive.dnaunion.com/sla/",
    "https://thrive.dnaunion.com/it-structure/",
]

def auto_crawl(base_url, max_pages=500):
    visited = set()
    queue = [base_url]
    domain = urlparse(base_url).netloc

    while queue and len(visited) < max_pages:
        url = queue.pop(0)
        if url in visited:
            continue

        try:
            r = requests.get(url, timeout=10)
            if "text/html" not in r.headers.get("Content-Type", ""):
                continue

            visited.add(url)
            yield url, r.text

            soup = BeautifulSoup(r.text, "html.parser")
            for a in soup.find_all("a", href=True):
                link = urljoin(url, a["href"])
                if urlparse(link).netloc == domain:
                    queue.append(link)
        except:
            continue

def manual_crawl():
    for url in sites:
        r = requests.get(url, timeout=10)
        if "text/html" not in r.headers.get("Content-Type", ""):
            continue

        yield url, r.text