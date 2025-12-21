# web_scraping/crawler.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def crawl(base_url, max_pages=500):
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
