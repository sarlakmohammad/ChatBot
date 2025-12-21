from core.db_tools.vector_db import VectorDB
from core.web_scraping.html_to_data import HD
from core.detect_intent import detect_intent
from core.db_tools.sql_db import SqlDB
from core.handlers.handle_aggregate import aggregate
from core.handlers.handle_semantic import semantic
from core.web_scraping.ingest_site import ingest_site
from config import VDB_PATH

class AskAi:
    def __init__(self, prompt: str):
        # extract data for ai
        ingest_site()
        # prompts
        self.__prompt = prompt

        self.__data = HD().data
        # collecting vector data
        self.__vectordb = VectorDB(VDB_PATH, )
        SqlDB.setup_db(self.__data, "employee")

    def run(self, user_message: str):
        is_aggregate = detect_intent(user_message)
        print(f"typr of question: {"aggegate" if is_aggregate else "suitable_table"}")
        if is_aggregate:
            return aggregate(user_message, self.__prompt)
        else:
            return semantic(user_message, self.__prompt)