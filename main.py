# import requirements
# from dotenv import load_dotenv
# from openai import OpenAI
# import os

# import my files
from core.prompt import load_prompt
from core.ai import AskAi

# prompt
SYSTEM_PROMPT = load_prompt("E:/dnaunion/prompts")

# create model
ai = AskAi(SYSTEM_PROMPT)

while True:
    user_message = input("User: ")
    reply = ai.run(user_message)
    print("Bot:", reply)