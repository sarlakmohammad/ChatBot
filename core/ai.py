from core.detect_intent import detect_intent
from core.handlers.handle_aggregate import aggregate
from core.handlers.handle_semantic import semantic
from aggregate_recognizer import rule_based_intent

class AskAi:
    def __init__(self, prompt: str, ingest: bool = False):
        # prompts
        self.__prompt = prompt

    def run(self, user_message: str):
        intent = rule_based_intent(user_message)
        if not intent:
            intent = detect_intent(user_message)
        print(f"type of question: {intent}")

        if intent == "aggregate":
            result = aggregate(user_message, self.__prompt)

            # If results are not obtained, use the semantic method.
            if "نتونستم" in result or "کوئری" in result:
                return semantic(user_message, self.__prompt)

            return result

        else:
            return semantic(user_message, self.__prompt)