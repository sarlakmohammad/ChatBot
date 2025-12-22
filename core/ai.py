from core.db_tools.vector_db import VectorDB
from core.web_scraping.html_to_data import HD
from core.detect_intent import detect_intent
from core.db_tools.sql_search import SqlDB
from core.handlers.handle_aggregate import aggregate
from core.handlers.handle_semantic import semantic
from config import VDB_PATH, DB_PATH

class AskAi:
    def __init__(self, prompt: str):
        # prompts
        self.__prompt = prompt
        # collecting and storing data
        self.__vectordb = VectorDB(VDB_PATH)
        self.__sqldb = SqlDB(,DB_PATH)

        self.__data = HD().data

    def run(self, user_message: str):
        is_aggregate = detect_intent(user_message)
        print(f"typr of question: {"aggegate" if is_aggregate else "suitable_table"}")
        if is_aggregate:
            return aggregate(user_message, self.__sqldb, self.__prompt)
        else:
            return semantic(user_message, self.__vectordb, self.__prompt)