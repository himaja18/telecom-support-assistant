import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # reads LLM_API_KEY from your .env file

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",  # send requests to Gemini
)

response = client.chat.completions.create(
    model="gemini-3.8-flash",
    messages=[{"role": "user", "content": "In one sentence, what does a home internet router do?"}],
)

print(response.choices[0].message.content)