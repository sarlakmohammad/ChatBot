import os
import requests
from dotenv import load_dotenv
from core.tools.vector_db import VectorDB
from core.tools.html_to_data import HD

# load .evv
load_dotenv()

# vars
ai_model = os.getenv("ai_model", "alibo/dorna:8b-instruct-q5")
chat_url = "http://localhost:11434/api/chat"

class AskAi:
    def __init__(self, prompt: str):
        self.__prompt = prompt
        self.__data = HD().data
        self.__vectordb = VectorDB(self.__data)

    def run(self, user_message: str):
        results = self.__vectordb.search_employee(user_message)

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
            "model": ai_model,
            "messages": [
                {"role": "system", "content": self.__prompt},
                {"role": "assistant", "content": data_prompt},
                {"role": "user", "content": user_message}
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 200
            }
        }

        r = requests.post(chat_url, json=payload)
        r.raise_for_status()

        return r.json()["message"]["content"]

    # def pre_process(self, ai_output):
    #     forbidden_phrases = ["طبق داده‌های شخصی", "محرمانه"]
    #     for w in forbidden_phrases:
    #         if w in ai_output:
    #             return "دسترسی به این اطلاعات مجاز نیست."
    #     return ai_output

    # def post_process(self, ai_output):
    #     forbidden_phrases = ["طبق داده‌های شخصی", "محرمانه"]
    #     for w in forbidden_phrases:
    #         if w in ai_output:
    #             return "دسترسی به این اطلاعات مجاز نیست."
    #     return ai_output