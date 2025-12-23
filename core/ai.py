from core.db_tools.vector_db import VectorDB
from core.web_scraping.html_to_data import HD
from core.web_scraping.ingest_site import ingest_site
from core.detect_intent import detect_intent
from core.handlers.handle_aggregate import aggregate
from core.handlers.handle_semantic import semantic
from config import VDB_PATH, DB_PATH

class AskAi:
    def __init__(self, prompt: str):
        # prompts
        self.__prompt = prompt
        # collecting ,storing and suggesting data
        ingest_site()

    def run(self, user_message: str):
        is_aggregate = detect_intent(user_message)
        print(f"typr of question: {"aggegate" if is_aggregate else "router"}")
        if is_aggregate:
            return aggregate(user_message, self.__prompt)
        else:
            return semantic(user_message, self.__prompt)