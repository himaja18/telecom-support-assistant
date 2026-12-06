# Telecom Support Assistant

An AI assistant that answers telecom customer support questions using a small set of help articles, and shows which article it used.

## How it works

1. **Find the article by meaning.** The question and each help article are turned into embeddings (lists of numbers that describe meaning) using Gemini. The code compares the numbers and picks the closest article, so "my connection is crawling" matches the slow internet article even though the word "crawling" is not in it.
2. **Answer from that article.** The question and the chosen article are sent to Gemini, with an instruction to answer only from that article. The assistant prints the answer and the source article.

## Files

| File | Purpose |
| --- | --- |
| `hello_ai.py` | First test: sends one question to Gemini |
| `search.py` | Simple search that matches words |
| `smart_search.py` | Search by meaning, using embeddings |
| `assistant.py` | The full assistant: find the article, then answer |
| `data/articles/` | Three made-up help articles |

## How to run

Requires Python 3.10 or later and a Gemini API key from Google AI Studio.

1. Clone the repository and open the folder.
2. Create and turn on a virtual environment:
   python3 -m venv .venv
   source .venv/bin/activate
3. Install the libraries:
   pip install openai python-dotenv
4. Create a file called `.env` containing:
   LLM_API_KEY=your-gemini-key
5. Run the assistant:
   python assistant.py

## Limitations

- Only three made-up articles; not real company data.
- It always picks the closest article, even when none fits. Gemini is told to say when the article does not answer the question, but there is no minimum match score yet.
- It recalculates the article embeddings on every run, so it is slow.
- It runs in the Terminal only; there is no web page.

## Next steps

- Hand off to a support agent when no article is a good enough match.
- Save the article embeddings so they are not recalculated each time.
- Split the work into multiple agents (router, finder, writer, checker).


