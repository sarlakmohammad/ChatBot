from core.detect_intent import detect_intent
from core.handlers.handle_aggregate import aggregate
from core.handlers.handle_semantic import semantic

class AskAi:
    def __init__(self, prompt: str, ingest: bool = False):
        # prompts
        self.__prompt = prompt

    def run(self, user_message: str):
        intent = detect_intent(user_message)
        print(f"type of question: {intent}")

        if intent == "aggregate":
            return aggregate(user_message, self.__prompt)
        else:
            return semantic(user_message, self.__prompt)