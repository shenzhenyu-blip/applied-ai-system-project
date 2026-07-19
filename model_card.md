# Model Card: Applied DocuBot

## Model Name

Applied DocuBot 1.0

## Base Project

This final project extends my Module 3 DocuBot project. The original system explored naive generation, retrieval-only search, and RAG for local project documentation. Applied DocuBot turns that prototype into a more complete applied AI system with guardrails, logs, tests, evaluation data, and a Mermaid architecture diagram.

## Goal / Task

The goal is to answer developer questions about a local documentation folder. The system should retrieve relevant snippets, generate a grounded answer, and refuse to answer when the documents do not support the question.

## Data Used

The system uses five local Markdown files in the `docs/` folder:

- `auth.md`
- `api_endpoints.md`
- `database.md`
- `deployment.md`
- `troubleshooting.md`

The data is small and synthetic, but it represents realistic internal engineering documentation. It includes API routes, authentication notes, database setup, deployment steps, and troubleshooting cases.

## Algorithm Summary

Applied DocuBot uses a RAG-style workflow:

1. Load Markdown files from the `docs/` folder.
2. Split the files into smaller chunks by heading and paragraph.
3. Tokenize the question and each chunk.
4. Score chunks using token overlap and inverse-document-frequency style weighting.
5. Estimate confidence based on score strength and matched terms.
6. Refuse to answer if evidence is too weak.
7. Generate an answer from retrieved snippets only.

If Gemini is configured, the system can ask Gemini to write the final answer using only retrieved snippets. If no Gemini key is configured, the system uses a local extractive generator so it can still run reproducibly.

## Intended Use

This system is intended for small project documentation search and explanation. It is useful for developers, students, or reviewers who need quick answers from a known folder of docs.

## Non-Intended Use

This system should not be used as a general web search engine, legal/medical advisor, or source of truth for information outside the local docs folder. It should not be trusted for production secrets, passwords, or private user data.

## Limitations and Biases

The system is limited by the documentation it receives. If a detail is missing from `docs/`, the bot cannot know it and should refuse to answer.

The retriever is keyword-based, so it works best when the user's question uses similar words to the documentation. It may miss correct evidence when the user asks with synonyms or vague wording.

The sample docs are small, which makes retrieval easier than in a real company repository. A larger system would need better chunking, semantic search, deduplication, and permission controls.

## Misuse Risks and Prevention

A user could misuse the system by asking it to guess private information, credentials, or unsupported implementation details. The main prevention is the guardrail: when retrieved evidence is weak, the answer becomes "I do not know based on the provided project documentation."

Another risk is overtrust. Because the answer looks confident, users might assume it is complete. To reduce this risk, the system displays confidence scores and evidence sources.

## Reliability Testing

I tested the system using both automated unit tests and a structured evaluation harness.

Automated tests check that:

- The loader finds docs and chunks.
- Retrieval finds the auth token source.
- Database questions retrieve database docs.
- RAG answers include evidence.
- Unsupported questions trigger a refusal.
- Empty input is rejected.
- Retrieval-only mode returns ranked snippets.

Evaluation results:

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

## What Surprised Me During Reliability Testing

The surprising part was that strong-looking answers are not the hardest problem. The harder problem is deciding when not to answer. The unsupported CEO phone number question helped prove that refusal behavior matters as much as normal answer behavior.

Another surprise was that keyword scoring can accidentally favor the wrong document if a troubleshooting page repeats endpoint names. I adjusted tokenization and tests to make sure the system retrieved the most useful source for common questions.

## Collaboration With AI

AI was helpful when I asked for ways to structure the final project into modules. The suggestion to separate document loading, retrieval, generation, guardrails, and evaluation made the code easier to explain and test.

One flawed AI suggestion was to rely too much on the LLM for final answer quality. That would make the project harder to run for graders without an API key and could hide retrieval mistakes. I changed the design so the system works without an LLM and only uses Gemini optionally after retrieval.

## Responsible AI Reflection

This project taught me that responsible AI requires evidence, not just fluent output. A chatbot that answers everything can feel impressive but may be unsafe if it guesses. A more responsible system should show what it used, track confidence, and refuse when it lacks support.

If I extended this project, I would add semantic embeddings, user permissions, and a stronger evaluator with more adversarial questions. I would also add source line numbers so users can jump directly to the exact documentation section.

## Ideas for Improvement

1. Add embeddings for better synonym matching.
2. Add document permissions so users only search docs they are allowed to see.
3. Add line-number citations for more precise evidence.
4. Add a web UI for easier demos.
5. Expand the evaluation set with more edge cases.
