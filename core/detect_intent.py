import requests
from config import DETECT_AI_MODEL

INTENT_PROMPT = """
        تو فقط باید *نوع* سوال رو تشخیص بدی.
        جواب تو *فقط* باید یکی از این دو کلمه باشد:
        aggregate
        semantic
        
        aggregate:
        سوالاتی که نیاز به شمارش، آمار، جمع، میانگین یا کل دیتابیس دارند 
        (مثل 'تعداد کارکنان چنده؟' یا 'میانگین حقوق کارکنان؟')
        
        semantic: 
        سوالاتی که با جستجو روی چند رکورد محدود قابل پاسخ هستند 
        (مثل 'آدرس ایمیل کامیار(امکان داره چند کامبار وجود داشته باشه)' یا 'شماره تلفن شخص چیه')
        
        Question:
    """

def detect_intent(question: str) -> str:
    payload = {
        "model": DETECT_AI_MODEL,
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
    intent = r.json()["message"]["content"].strip().lower()

    if intent not in ("aggregate", "semantic"):
        return "semantic"  # fallback safe
    return intent

print(detect_intent("ایمیل تمام کارکنان کشور ایران رو بده"))