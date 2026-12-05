from pathlib import Path

STOP_WORDS = {"my", "is", "the", "a", "an", "i", "to", "and", "of", "it", "this", "your", "in", "for", "why", "how"}

def get_words(text):
    words = {word.strip("?.,!:()") for word in text.lower().split()}
    return words - STOP_WORDS  # remove filler words
    
def get_words(text):
    words = {word.strip("?.,!:()") for word in text.lower().split()}
    return words - STOP_WORDS  # remove filler words
def load_articles():
    articles = {}
    for file in Path("data/articles").glob("*.md"):
        articles[file.name] = file.read_text()
    return articles

def search(question, articles):
    question_words = get_words(question)
    best_name, best_score = None, 0
    for name, text in articles.items():
        score = len(question_words & get_words(text))  # shared words
        if score > best_score:
            best_name, best_score = name, score
    return best_name

articles = load_articles()
question = input("Your question: ")
print("Best article:", search(question, articles))