import pandas as pd
import sqlite3
import requests
from config import DB_AI_MODEL, CHAT_URL, DB_PATH

def setup_db(data, table_name:str):
    conn = sqlite3.connect(DB_PATH)
    if data:
        df = pd.DataFrame(data)
        df.to_sql(table_name, conn, if_exists='replace', index=False)
    conn.close()

def generate_sql(user_message, prompt, table_name:str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    schema_info = cursor.fetchall()
    conn.close()

    schema_str = "\n".join([f"Column: {col[1]}, Type: {col[2]}" for col in schema_info])

    sql_prompt = f"""
        تو یک متخصص SQL هستی. سؤال کاربر:
        {user_message}
        
        جدول: {table_name} 
        Schema:
        {schema_str}

        یک query SQL معتبر بنویس که aggregation مورد نیاز رو انجام بده (مثل COUNT, SUM, AVG).
        فقط query SQL رو برگردون، بدون توضیح. مثلاً: SELECT COUNT(*) FROM table
    """

    payload = {
        "model": DB_AI_MODEL,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": sql_prompt}
        ],
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 100
        }
    }

    r = requests.post(CHAT_URL, json=payload)
    r.raise_for_status()

    sql_query = r.json()["message"]["content"].strip()
    print(f"query string:{sql_query}")
    return sql_query

def execute_aggregate(sql_query):
    conn = sqlite3.connect(DB_PATH)
    try:
        df_result = pd.read_sql_query(sql_query, conn)
        result_str = df_result.to_json(orient='records')
        print(f"result string:{result_str}")
        return result_str
    except Exception as e:
        raise ValueError(f"Error in query: {str(e)} (query: {sql_query})")
    finally:
        conn.close()