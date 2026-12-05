import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

def embed(text):
    # turn text into a list of numbers that represents its meaning
    response = client.embeddings.create(model="gemini-embedding-001", input=text)
    return response.data[0].embedding

def similarity(a, b):
    # how close two meanings are on the "map": closer to 1 = more similar
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(y * y for y in b) ** 0.5
    return dot / (size_a * size_b)

articles = {f.name: f.read_text() for f in Path("data/articles").glob("*.md")}
article_vectors = {name: embed(text) for name, text in articles.items()}

question = input("Your question: ")
question_vector = embed(question)

for name, vector in article_vectors.items():
    print(name, round(similarity(question_vector, vector), 3))

best = max(article_vectors, key=lambda name: similarity(question_vector, article_vectors[name]))
print("Best article:", best)