import os
import json
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

def embed(text):
    response = client.embeddings.create(model="gemini-embedding-001", input=text)
    return response.data[0].embedding

def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(y * y for y in b) ** 0.5
    return dot / (size_a * size_b)

# Step 1: find the best article (same as smart_search.py)
articles = {f.name: f.read_text() for f in Path("data/articles").glob("*.md")}
saved_file = Path("embeddings.json")

if saved_file.exists():
    # Tuesday: the file is there, so read the saved numbers
    article_vectors = json.loads(saved_file.read_text())
else:
    # Monday: no file yet, so ask Gemini, then save the numbers
    article_vectors = {name: embed(text) for name, text in articles.items()}
    saved_file.write_text(json.dumps(article_vectors))
question = input("Your question: ")
question_vector = embed(question)
best = max(article_vectors, key=lambda name: similarity(question_vector, article_vectors[name]))
best_score = similarity(question_vector, article_vectors[best])

if best_score < 0.6:
    print("Sorry, I can't help with that. A support agent will contact you.")
    exit()

# Step 2: give Gemini the question plus that article, and ask for an answer
instructions = (
    "You are a telecom support assistant. Answer the customer's question "
    "using only the article below. If the article does not answer it, say so."
)
prompt = f"Article ({best}):\n{articles[best]}\n\nCustomer question: {question}"

response = client.chat.completions.create(
    model="gemini-3.8-flash",
    messages=[
        {"role": "system", "content": instructions},
        {"role": "user", "content": prompt},
    ],
)

print("\nAnswer:", response.choices[0].message.content)
print("Source:", best)