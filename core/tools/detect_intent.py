import requests

INTENT_PROMPT = """
    تو فقط باید نوع سؤال را تشخیص بدهی.
    پاسخ فقط یکی از این دو کلمه باشد:
    
    aggregate
    semantic
    
    aggregate:
    - سوالاتی که نیاز به شمارش، آمار، جمع، میانگین یا کل دیتابیس دارند
    
    semantic:
    - سوالاتی که با جستجو روی چند رکورد قابل پاسخ هستند
    
    سؤال:
    """

def detect_intent(question: str) -> bool:
    payload = {
        "model": "qwen2.5:7b",
        "messages": [
            {"role": "system", "content": INTENT_PROMPT},
            {"role": "user", "content": question}
        ],
        "stream": False,
        "options": {
            "temperature": 0.0
        }
    }

    r = requests.post("http://localhost:11434/api/chat", json=payload)
    r.raise_for_status()

    if r.json()["message"]["content"].strip().lower() == "aggregate":
        return True
    return False
