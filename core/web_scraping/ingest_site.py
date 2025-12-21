# web_scraping/ingest_site.py
from crawler import crawl
from extractor import html_to_text
from classifier import classify_page
from chunker import chunk
from hashlib import sha1
from bs4 import BeautifulSoup
from core.cache.page_state import PageState
from core.db_tools.vector_db import VectorDB
from config import VDB_PATH, BASE_URL

page_state = PageState()

def ingest_site():
    for url, html in crawl(BASE_URL):
        text = html_to_text(html)
        if not text:
            continue

        if not page_state.is_changed(url, text):
            print(f"[SKIP] unchanged page: {url}")
            continue

        soup = BeautifulSoup(html, "html.parser")
        title = soup.title.string if soup.title else ""

        collection_name = classify_page(url, title, text)
        vdb = VectorDB(
            path=VDB_PATH,
            collection_name=collection_name
        )

        chunks = chunk(text)

        ids, docs, embeds, metas = [], [], [], []

        for i, ch in enumerate(chunks):
            cid = sha1((url + ch).encode()).hexdigest()
            ids.append(cid)
            docs.append(ch)
            metas.append({
                "url": url,
                "title": title,
                "chunk": i
            })

        vdb.upsert(docs,metas,ids)

        print(f"[OK] {url} → collection: {collection_name}")