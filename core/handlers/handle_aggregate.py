import requests
from config import AGGREGATE_AI_MODEL, CHAT_URL
from core.db_tools.sql_search import SqlSearch

def aggregate(user_message ,prompt):
    sql = SqlSearch()
    try:
        query = sql.generate_sql_query(user_message, prompt)
        try:
            result = sql.execute_aggregate(query)

            if not result.success:
                return "نتونستم نتیجه‌ی معتبری از دیتابیس بگیرم."

            response_prompt = f"""
            نتیجه:
            {result}
    
            پاسخ فارسی طبیعی بده.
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
        except Exception:
            return "کوئری تولیدشده معتبر نبود، دارم با روش دیگه تلاش می‌کنم."

    except Exception:
        return "نتونستم کوئری مناسبی بسازم، لطفاً سوال رو واضح‌تر بپرس."