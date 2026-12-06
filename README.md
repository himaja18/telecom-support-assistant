# Telecom Support Assistant

An AI assistant that answers telecom customer support questions from a set of help articles. A team of agents routes the question, finds the right article, writes the answer, and checks it before the customer sees it. When it cannot answer reliably, it hands off to a human support agent.

## How it works

```mermaid
flowchart LR
    Q[Customer question] --> R[Router]
    R -- other --> H[Hand off to support agent]
    R -- internet / billing --> F[Finder]
    F -- score below 0.6 --> H
    F -- good match --> W[Writer]
    W --> C[Checker]
    C -- fail --> H
    C -- pass --> A[Answer with source]
```

| Agent | Job |
| --- | --- |
| Router | Reads the question and labels it internet, billing, or other. Off-topic questions are handed off straight away. |
| Finder | Finds the closest article by meaning, using Gemini embeddings (lists of numbers that describe meaning). |
| Writer | Writes a short answer using only the chosen article. |
| Checker | Compares the answer with the article and replies pass or fail (LLM-as-a-judge). Only a pass reaches the customer. |
| Manager | The `run_team` function, which passes the question from one agent to the next. |

### Safety features

- **Guardrail:** if the best article scores below 0.6, the assistant hands off instead of guessing.
- **Checker:** answers containing facts that are not in the article are blocked.
- **Fallback:** if a Gemini request fails (for example, too many requests), the assistant hands off politely instead of crashing.

### Saved embeddings

The article embeddings are calculated once and saved to `embeddings.json`. Later runs read the file instead of recalculating them. Delete the file after changing an article so it is rebuilt.

## Files

| File | Purpose |
| --- | --- |
| `multi_agent.py` | The full multi-agent assistant |
| `assistant.py` | Earlier single-step version: find the article, then answer |
| `smart_search.py` | Search by meaning, printing a score for each article |
| `search.py` | First version: simple search that matches words |
| `hello_ai.py` | First test: sends one question to Gemini |
| `data/articles/` | Three made-up help articles |

## How to run

Requires Python 3.10 or later and a Gemini API key from Google AI Studio.

1. Clone the repository and open the folder.
2. Create and turn on a virtual environment:
   `python3 -m venv .venv` then `source .venv/bin/activate`
3. Install the libraries:
   `pip install openai python-dotenv`
4. Create a file called `.env` containing:
   `LLM_API_KEY=your-gemini-key`
5. Run the assistant:
   `python multi_agent.py`

Example questions: "my connection is crawling" (internet), "my bill went up" (billing), "how do I add a new line" (handed off).

## Limitations

- Only three made-up articles; not real company data.
- The 0.6 cutoff was chosen from a small number of test questions.
- The router only knows two topics, so valid telecom questions such as adding a phone line are handed off.
- Each question makes four Gemini requests, so free-tier rate limits are reached quickly.
- It runs in the Terminal only; there is no web page.

## Next steps

- Build a set of test questions with expected results, and measure accuracy.
- Test the checker against deliberately wrong answers.
- Rebuild the agent flow with LangGraph.
- Add a simple web page.