import os
import json
from pathlib import Path

import openai
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

HANDOFF = "A support agent will contact you."


# ---------- Agent 1: Router ----------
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


# ---------- Tools the finder uses ----------
def embed(text):
    response = client.embeddings.create(model="gemini-embedding-001", input=text)
    return response.data[0].embedding


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(y * y for y in b) ** 0.5
    return dot / (size_a * size_b)


articles = {f.name: f.read_text() for f in Path("data/articles").glob("*.md")}


def load_article_vectors():
    saved_file = Path("embeddings.json")
    if saved_file.exists():
        return json.loads(saved_file.read_text())
    vectors = {name: embed(text) for name, text in articles.items()}
    saved_file.write_text(json.dumps(vectors))
    return vectors


# ---------- Agent 2: Finder ----------
def finder_agent(question, article_vectors):
    # Job: find the best matching article and its score
    question_vector = embed(question)
    best = max(article_vectors, key=lambda name: similarity(question_vector, article_vectors[name]))
    score = similarity(question_vector, article_vectors[best])
    return best, score


# ---------- Agent 3: Writer ----------
def writer_agent(question, article_name):
    # Job: write a clear answer using only the article
    instructions = (
        "You are the writer of a telecom support team. Answer the customer's question "
        "using only the article below. Keep it short and easy to follow. "
        "If the article does not answer the question, say so."
    )
    prompt = f"Article ({article_name}):\n{articles[article_name]}\n\nCustomer question: {question}"
    response = client.chat.completions.create(
        model="gemini-3.8-flash",
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content


# ---------- Agent 4: Checker ----------
def checker_agent(answer, article_name):
    # Job: confirm every fact in the answer comes from the article
    instructions = (
        "You are the checker of a telecom support team. Compare the answer with the article. "
        "Reply with exactly one word: pass if every fact in the answer comes from the article, "
        "or fail if the answer adds or changes any fact."
    )
    prompt = f"Article:\n{articles[article_name]}\n\nAnswer:\n{answer}"
    response = client.chat.completions.create(
        model="gemini-3.8-flash",
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content.strip().strip(".").lower()


# ---------- Manager: passes the question through the team ----------
def run_team(question):
    topic = router_agent(question)
    print("Router says:", topic)
    if topic == "other":
        print("Sorry, I can't help with that.", HANDOFF)
        return

    article_vectors = load_article_vectors()
    best, score = finder_agent(question, article_vectors)
    print("Finder found:", best, "with score", round(score, 3))
    if score < 0.6:
        print("Sorry, I couldn't find a good match.", HANDOFF)
        return

    answer = writer_agent(question, best)
    verdict = checker_agent(answer, best)
    print("Checker says:", verdict)
    if verdict != "pass":
        print("Sorry, I couldn't confirm the answer.", HANDOFF)
        return

    print("\nAnswer:", answer)
    print("Source:", best)


question = input("Your question: ")
try:
    run_team(question)
except openai.APIError:
    # Any Gemini failure (too many requests, no connection, etc.) ends in a polite handoff
    print("Sorry, the assistant is busy right now.", HANDOFF)