# import requirements
from core.web_scraping.ingest_site import ingest_site

# import my files
from core.prompt import load_prompt
from core.ai import AskAi

# prompt
SYSTEM_PROMPT = load_prompt("E:/dnaunion/prompts")

# collecting ,storing and caching data
ingest_site()

# create model
ai = AskAi(SYSTEM_PROMPT)

while True:
    user_message = input("User: ")
    reply = ai.run(user_message)
    print("Bot:", reply)