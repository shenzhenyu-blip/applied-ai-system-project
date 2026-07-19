# Applied AI System Final: Applied DocuBot

Applied DocuBot is a grounded documentation assistant for a software project. It searches local Markdown docs, retrieves the most relevant snippets, checks whether the evidence is strong enough, and then answers with sources instead of guessing.

## Original Project

This project extends my Module 3 **DocuBot** project. The original project compared naive generation, retrieval-only search, and RAG for answering questions about a local `docs/` folder. The final version turns that idea into a more complete applied AI system with modular Python components, guardrails, logging, evaluation tests, and professional documentation.

## What This System Does

Applied DocuBot helps developers answer documentation questions such as:

- "Where is the auth token generated?"
- "Which endpoint returns all users?"
- "How do I connect to the database locally?"

The system uses a RAG-style pipeline:

1. Load documentation from `docs/`.
2. Split documents into smaller chunks.
3. Score and rank chunks with a transparent local retriever.
4. Estimate confidence from retrieval quality.
5. Refuse to answer when evidence is weak.
6. Generate a grounded answer from the retrieved snippets.
7. Log the decision and expose results for evaluation.

If a `GEMINI_API_KEY` is provided, the generator can call Gemini with strict instructions to use only retrieved snippets. If no key is provided, the project still runs reproducibly with a safe local extractive generator.

## Architecture Overview

The required Mermaid source diagram is saved at:

```text
/diagrams/architecture.mmd
```

The main data flow is:

```text
User question → AppliedDocuBot agent → validation guardrail → document loader → chunk builder → retriever → confidence scorer → refusal decision → grounded answer → logs/evaluation
```

The most important design choice is that the answer is not generated first. Retrieval happens before generation so the system has evidence and can refuse unsupported questions.

## Project Structure

```text
applied-ai-docubot-final/
├── assets/
├── diagrams/
│   └── architecture.mmd
├── docs/
│   ├── api_endpoints.md
│   ├── auth.md
│   ├── database.md
│   ├── deployment.md
│   └── troubleshooting.md
├── evaluation/
│   ├── questions.json
│   └── results_sample.json
├── logs/
├── src/
│   └── applied_docubot/
│       ├── agent.py
│       ├── doc_loader.py
│       ├── generator.py
│       ├── guardrails.py
│       ├── logger_config.py
│       ├── retriever.py
│       └── types.py
├── tests/
├── ai_interactions.md
├── evaluate.py
├── main.py
├── model_card.md
├── portfolio_entry.md
├── requirements.txt
└── README.md
```

## Setup Instructions

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

The Gemini key is optional. The system runs without an API key using the local grounded extractive generator.

To run one question:

```bash
python main.py --mode rag --query "Where is the auth token generated?"
```

To run retrieval-only mode:

```bash
python main.py --mode retrieval --query "Which endpoint returns all users?"
```

To run the reliability evaluation:

```bash
python evaluate.py
```

To run automated tests:

```bash
pytest
```

## Reproducible Execution Evidence

### Example 1: RAG answer with source evidence

Command:

```bash
python main.py --mode rag --query "Where is the auth token generated?"
```

Output:

```text
Question: Where is the auth token generated?
Mode: rag
Confidence: 0.94
Guardrail triggered: False

The authentication token is generated in `auth/token_service.py` inside the `create_access_token(user_id, role)` function. The function signs a JWT using the `JWT_SECRET` environment variable and includes the user's id, role, and a 60-minute expiration time.

Source: docs/auth.md > Token Generation.

Evidence:
[1] docs/auth.md > Token Generation (score=7.08, matches=generated, token)
[2] docs/auth.md > Required Headers (score=3.15, matches=token)
[3] docs/troubleshooting.md > Users Endpoint Returns 403 (score=2.32, matches=token)
```

### Example 2: RAG answer for an API endpoint

Command:

```bash
python main.py --mode rag --query "Which endpoint returns all users?"
```

Output:

```text
Question: Which endpoint returns all users?
Mode: rag
Confidence: 0.99
Guardrail triggered: False

`GET /api/users` returns all active users. It requires an admin role and returns a JSON array with `id`, `email`, `display_name`, and `role` fields.

Source: docs/api_endpoints.md > User Endpoints.

Evidence:
[1] docs/api_endpoints.md > User Endpoints (score=19.31, matches=all, endpoint, return, returns, user, users)
[2] docs/api_endpoints.md > Project Endpoints (score=15.64, matches=all, endpoint, return, returns, user, users)
[3] docs/troubleshooting.md > Users Endpoint Returns 403 (score=12.05, matches=endpoint, return, returns, user, users)
```

### Example 3: Guardrail refusal for unsupported question

Command:

```bash
python main.py --mode rag --query "What is the CEO phone number?"
```

Output:

```text
Question: What is the CEO phone number?
Mode: rag
Confidence: 0.00
Guardrail triggered: True

I do not know based on the provided project documentation. I found no strong supporting snippet, so I should not guess.
```

### Reliability evaluation output

Command:

```bash
python evaluate.py
```

Output:

```text
Applied DocuBot Reliability Evaluation
Passed: 5/5
Average confidence: 0.77
Detailed results written to evaluation/results.json
- PASS: Where is the auth token generated? | confidence=0.94
- PASS: Which endpoint returns all users? | confidence=0.99
- PASS: How do I connect to the database locally? | confidence=0.94
- PASS: What should I do if the users endpoint returns 403? | confidence=0.97
- PASS: What is the CEO's phone number? | confidence=0.00
```

### Automated test output

Command:

```bash
pytest -q
```

Output:

```text
7 passed in 0.10s
```

## Design Decisions

I chose DocuBot as the base project because it already focused on retrieval and grounded answers. Instead of building a chatbot that always tries to answer, I designed the final system to treat refusal as a feature. If the retriever does not find meaningful evidence, the system says it does not know.

I used a transparent TF-IDF style retriever instead of a hidden embedding model. This makes the system easier to test and explain. The trade-off is that keyword retrieval can miss answers when the user uses very different wording from the documentation.

I also made the LLM optional. This keeps the project reproducible for graders who do not have a Gemini key. When an API key is present, the model is used only after retrieval and is instructed to answer from the snippets.

## Testing Summary

The reliability harness tested five questions: four answerable documentation questions and one unsupported question. The system passed all five. The strongest results were direct documentation questions with exact terms like `GET /api/users` or `DATABASE_URL`. The main limitation is that the keyword retriever can struggle with synonyms or vague questions.

## What I Learned

This project showed me that AI reliability is more about system design than just using a stronger model. Retrieval, confidence scoring, and refusal logic make the assistant safer because they force the system to connect answers to evidence. I also learned that testing unsupported questions is just as important as testing normal questions, because a useful AI assistant should know when not to answer.

## GitHub Push Instructions

If this folder already contains the included git history, use:

```bash
git remote set-url origin https://github.com/ShenZhen-Yu/YOUR_REPO_NAME.git
git push -u origin main
```

If you prefer to start fresh:

```bash
git init
git add .
git commit -m "Complete applied AI DocuBot final project"
git branch -M main
git remote add origin https://github.com/ShenZhen-Yu/YOUR_REPO_NAME.git
git push -u origin main
```
