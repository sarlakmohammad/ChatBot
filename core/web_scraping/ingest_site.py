import hashlib
from crawler import manual_crawl
from employee_html import HD
from extractor import extract_structured_text
from classifier import classify_page_manual
from chunker import create_chunks
# from ingest_state import ingest_needed //timing ingest
from bs4 import BeautifulSoup
from core.db_tools.vector_db import VectorDB
from core.db_tools.sql_store import SQLStore
from config import VDB_PATH,DB_PATH,BASE_URL

def make_page_id(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()

def make_chunk_id(url: str, chunk_text: str) -> str:
    return hashlib.sha1((url + chunk_text).encode()).hexdigest()

def ingest_employee_site(enabled: bool = True):
    # if not enabled -> exit
    if not enabled:
        return
    # connect to database
    sql = SQLStore(path=DB_PATH)
    vdb = VectorDB(path=VDB_PATH)
    # ingest ext-numbers page
    employee = HD()
    # datas
    url = employee.url
    title = employee.title
    page_id = make_page_id(url)
    text = employee.text
    collection = "employees_info"

    # ---------- SQL (page-level, cached internally) ----------
    page_updated = sql.upsert_page(
        page_id=page_id,
        url=url,
        title=title,
        content=text,
        collection=collection
    )

    if not page_updated:
        print(f"[SKIP] unchanged page: {url}")
        return

    # ---------- Chunk-level ----------
    docs, metas, ids = [], [], []

    for idx, ch in enumerate(employee.chunks):
        cid = make_chunk_id(url, ch)

        changed = sql.chunk_changed(
            chunk_id=cid,
            page_id=page_id,
            chunk_text=ch,
            collection=collection
        )

        if not changed:
            continue

        docs.append(ch)
        ids.append(cid)
        metas.append({
            "url": url,
            "title": title,
            "chunk_index": idx,
            "page_id": page_id,
            "collection": collection
        })

    # ---------- Vector ----------
    if docs:
        vdb.upsert(
            collection_name=collection,
            documents=docs,
            metadatas=metas,
            ids=ids
        )

    print(f"[OK] {url} → collection: {collection}")
    print(f"[OK] {url} → new chunks: {len(docs)}")


def ingest_site(enabled: bool = True):
    # if not enabled -> exit
    if not enabled:
        return

    # if not force and not ingest_needed(DB_PATH): //timing ingest
    #     print("[INGEST] skipped (recently ingested)")
    #     return

    # connect to database
    sql = SQLStore(path=DB_PATH)
    vdb = VectorDB(path=VDB_PATH)

    for url, html in manual_crawl():
        # extract text from html
        extractor = extract_structured_text(html)
        text = extractor["full_text"]
        if not text:
            continue

        soup = BeautifulSoup(html, "html.parser")
        title = soup.title.string.strip() if soup.title else ""

        collection = classify_page_manual(url)

        page_id = make_page_id(url)

        # ---------- SQL (page-level, cached internally) ----------
        page_updated = sql.upsert_page(
            page_id=page_id,
            url=url,
            title=title,
            content=text,
            collection=collection
        )

        if not page_updated:
            print(f"[SKIP] unchanged page: {url}")
            continue

        # ---------- Chunk-level ----------
        docs, metas, ids = [], [], []
        chunks = create_chunks(extractor["chunks"])

        for idx, ch in enumerate(chunks):
            cid = make_chunk_id(url, ch)

            changed = sql.chunk_changed(
                chunk_id=cid,
                page_id=page_id,
                chunk_text=ch,
                collection=collection
            )

            if not changed:
                continue

            docs.append(ch)
            ids.append(cid)
            metas.append({
                "url": url,
                "title": title,
                "chunk_index": idx,
                "page_id": page_id,
                "collection": collection
            })

        # ---------- Vector ----------
        if docs:
            vdb.upsert(
                collection_name=collection,
                documents=docs,
                metadatas=metas,
                ids=ids
            )

        print(f"[OK] {url} → collection: {collection}")
        print(f"[OK] {url} → new chunks: {len(docs)}")