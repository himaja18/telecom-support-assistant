import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


def router_agent(question):
    # Job: decide what the question is about, in one word
    instructions = (
        "You are the router of a telecom support team. "
        "Read the customer's question and reply with exactly one word: "
        "internet, billing, or other. "
        "Use 'other' if the question is not about home internet or billing."
    )
    response = client.chat.completions.create(
        model="gemini-3.8-flash",
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content.strip().lower()


question = input("Your question: ")
print("Router says:", router_agent(question))