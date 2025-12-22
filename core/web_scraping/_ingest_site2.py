# web_scraping/ingest_site.py
import hashlib
from crawler import crawl
from extractor import html_to_text
from classifier import classify_page
from chunker import chunk
from hashlib import sha1
from bs4 import BeautifulSoup
from core.cache.page_state import PageState
from core.db_tools.vector_db import VectorDB
from core.db_tools.sql_store import SQLStore
from config import VDB_PATH,DB_PATH,BASE_URL

page_state = PageState()

def make_id(url: str, chunk: str) -> str:
    return hashlib.sha1((url + chunk).encode()).hexdigest()

def ingest_page():
    sql = SQLStore(path=DB_PATH)
    vdb = VectorDB(path=VDB_PATH)

    for url, html in crawl(BASE_URL):
        text = html_to_text(html)
        if not text:
            continue

        if not page_state.is_changed(url, text):
            print(f"[SKIP] unchanged page: {url}")
            continue

        soup = BeautifulSoup(html, "html.parser")
        title = soup.title.string if soup.title else ""

        collection = classify_page(url, title, text)
        chunks = chunk(text)

        ids, docs, embeds, metas = [], [], [], []

        for i, ch in enumerate(chunks):
            cid = make_id(url, ch)
            ids.append(cid)
            docs.append(ch)
            metas.append({
                "url": url,
                "title": title,
                "chunk": i
            })

        vdb.upsert(collection,docs,metas,ids)

        print(f"[OK] {url} → collection: {collection}")