import requests
from config import SEMANTIC_AI_MODEL, CHAT_URL
from core.db_tools.vector_db import VectorDB
from core.router.collection_router import CollectionRouter

def semantic(user_message, prompt):
    router = CollectionRouter()
    vector_db = VectorDB()
    collections = router.route(user_message)

    results = vector_db.search(
        query=user_message,
        collections=collections
    )

    context = ""
    for i, r in enumerate(results):
        context += f"""
        ---رکورد {i + 1} ({r['collection']}) ---
        {r['document']}
        """

    data_prompt = f"""
        این اطلاعات از دیتابیس کارکنان استخراج شده‌اند:

        {context}

        حالا فقط بر اساس اطلاعات بالا به سؤال زیر پاسخ بده:
        {user_message}
    """

    payload = {
        "model": SEMANTIC_AI_MODEL,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "assistant", "content": data_prompt},
            {"role": "user", "content": user_message}
        ],
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 200
        }
    }

    r = requests.post(CHAT_URL, json=payload)
    r.raise_for_status()

    return r.json()["message"]["content"]