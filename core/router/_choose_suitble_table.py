import requests
import json
from list_of_schemas import get_schemas

def route_tables(question: str) -> list[str]:

    schemas = get_schemas()
    schema_str = json.dumps(schemas, ensure_ascii=False, indent=2)

    router_prompt = f"""
        تو یک سیستم مسیریابی دیتابیس هستی.
        
        بر اساس سؤال کاربر، مشخص کن کدام جدول‌ها برای پاسخ لازم هستند.
        
        فقط نام جدول‌ها را به صورت JSON لیست کن.
        هیچ توضیحی ننویس.
        
        table schemas:
        {schema_str}
        
        ساختار خروجی:
        {{
          "tables": ["employees"]
        }}
        
        سؤال:
        {question}
    """

    payload = {
        "model": "qwen2.5:7b",
        "messages": [
            {"role": "system", "content": router_prompt},
            {"role": "user", "content": question}
        ],
        "stream": False,
        "options": {"temperature": 0}
    }

    try:
        r = requests.post("http://localhost:11434/api/chat", json=payload)
        r.raise_for_status()
        data = json.loads(r.json()["message"]["content"])
        return data["tables"]
    except Exception as e:
        raise ValueError(f"Error in routing: {str(e)}")