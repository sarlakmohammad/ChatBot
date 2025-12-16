def pre_process(ai_output):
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