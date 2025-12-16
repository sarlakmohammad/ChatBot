from core.tools.vector_db import VectorDB
from core.tools.html_to_data import HD
from core.tools.detect_intent import detect_intent
from core.db_utils import setup_db
from core.ai_handlers import handle_aggregate, handle_semantic
from config import VDB_PATH

class AskAi:
    def __init__(self, prompt: str):
        self.__prompt = prompt
        self.__data = HD().data
        self.__vectordb = VectorDB(self.__data, VDB_PATH, "employee")
        setup_db(self.__data, "employee")

    def run(self, user_message: str):
        is_aggregate = detect_intent(user_message)
        print(f"typr of question: {"aggegate" if is_aggregate else "semantic"}")
        if is_aggregate:
            return handle_aggregate(user_message, self.__prompt)
        else:
            return handle_semantic(user_message, self.__prompt, self.__vectordb)