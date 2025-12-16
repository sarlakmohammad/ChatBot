import requests
from config import AGGREGATE_AI_MODEL,SEMANTIC_AI_MODEL, CHAT_URL
from core.db_utils import generate_sql, execute_aggregate

def handle_aggregate(user_message, prompt):
    sql_query = generate_sql(user_message, prompt)

    try:
        result_str = execute_aggregate(sql_query)

        response_prompt = f"""
            نتیجه aggregation: {result_str}
            حالا یک پاسخ طبیعی و فارسی به سؤال کاربر بده: {user_message}
        """

        payload = {
            "model": AGGREGATE_AI_MODEL,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": response_prompt}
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
    except ValueError as e:
        return str(e)

def handle_semantic(user_message, prompt, vectordb):
    results = vectordb.search_info(user_message)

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