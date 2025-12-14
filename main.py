# import requirements
from dotenv import load_dotenv
from openai import OpenAI
import os

# import my files
from core.prompt import load_prompt
from core.ai import AskAi

# load api
load_dotenv()
Api_Key = os.getenv("api_token")
client = OpenAI(base_url='https://api.gapgpt.app/v1', api_key=Api_Key)

# prompt
SYSTEM_PROMPT = load_prompt("E:/dnaunion/prompts")

# create model
ai = AskAi(client, SYSTEM_PROMPT)

while True:
    user_message = input("User: ")
    reply = ai.run(user_message)
    print("Bot:", reply)