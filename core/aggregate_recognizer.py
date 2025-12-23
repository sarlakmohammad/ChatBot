AGGREGATE_KEYWORDS = [
    "چند", "تعداد", "میانگین", "جمع", "کل", "آمار", "درصد"
]

def rule_based_intent(text: str) -> str | None:
    for k in AGGREGATE_KEYWORDS:
        if k in text:
            return "aggregate"
    return None