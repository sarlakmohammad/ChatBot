import requests
from config import SEMANTIC_AI_MODEL, CHAT_URL
from core.db_tools.vector_db import VectorDB

def semantic(user_message, vector_db : VectorDB ,prompt):
    results = vector_db.search(user_message)

    docs = results["documents"][0]

    context = ""
    for i, doc in enumerate(docs):
        context += f"--- رکورد {i + 1} ---\n{doc}\n\n"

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