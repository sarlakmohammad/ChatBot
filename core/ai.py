from openai import OpenAI
from core.tools.vector_db import VectorDB
from core.tools.html_to_data import HD
# from pre_filter import preprocess
# from post_filter import postprocess

class AskAi():
    def __init__(self, client:OpenAI, prompt:str):
        # data
        self.__client = client
        self.__prompt = prompt
        self.__db = HD().data
        self.__vectordb = VectorDB(client, self.__db)

        # process
        ### safe input
        # self._safe_in = preprocess(response.choices[0].message.content)
        ### safe output
        # self._safe_out = self.post_process(response.choices[0].message.content)

    def run(self,user_message:str):
        results = self.__vectordb.search_employee(user_message)

        docs = results["documents"][0]
        metadata = results["metadatas"][0]

        context = ""
        for i in range(len(docs)):
            context += f"--- رکورد {i + 1} ---\n{docs[i]}\n\n"

        data_prompt = f"""
            این اطلاعات از دیتابیس کارکنان استخراج شده‌اند:

            {context}

            حالا فقط بر اساس اطلاعات بالا به سؤال زیر پاسخ بده:
            {user_message}
            """

        response = self.__client.chat.completions.create(
            model="gpt-5.1",
            messages=[
                {"role": "system", "content": self.__prompt},
                {"role": "assistant", "content": data_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.1,
            max_tokens=200
        )

        return response.choices[0].message.content

    def pre_process(self,ai_output):
        forbidden_phrases = ["طبق داده‌های شخصی", "محرمانه"]
        for w in forbidden_phrases:
            if w in ai_output:
                return "دسترسی به این اطلاعات مجاز نیست."
        return ai_output

    def post_process(ai_output):
        forbidden_phrases = ["طبق داده‌های شخصی", "محرمانه"]
        for w in forbidden_phrases:
            if w in ai_output:
                return "دسترسی به این اطلاعات مجاز نیست."
        return ai_output