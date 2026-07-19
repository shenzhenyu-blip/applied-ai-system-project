# AI Interaction Log

This file summarizes how AI assistance was used while completing the final applied AI system project.

## Interaction 1: Planning the Final Project

**Prompt idea used:**

> I have a previous DocuBot project that searches local docs. Help me redesign it into a final applied AI system with a professional folder structure, RAG behavior, guardrails, tests, and a model card.

**Useful result:**

The AI suggested splitting the system into separate modules:

- document loader
- retriever
- generator
- guardrails
- agent/orchestrator
- evaluation harness

**How I used it:**

I used this structure because it makes the system easier to test and explain. The final code separates each responsibility into its own file under `src/applied_docubot/`.

## Interaction 2: Retrieval Design

**Prompt idea used:**

> For a small local documentation assistant, compare simple keyword retrieval, TF-IDF retrieval, and embeddings. Which one is easiest to explain and test for a class project?

**Useful result:**

The AI explained that embeddings are more flexible, but TF-IDF/token overlap is easier to test, reproduce, and explain without external services.

**How I used it:**

I chose a transparent local scoring system so the project can run without API keys and still demonstrate RAG behavior.

## Interaction 3: Flawed Suggestion

**Prompt idea used:**

> Should the system always call Gemini to generate the answer?

**Flawed result:**

The AI initially suggested making Gemini the main answer generator. That would make the project less reproducible for graders without a Gemini API key and could make tests inconsistent.

**Correction:**

I made Gemini optional. The system uses a local extractive generator by default and only calls Gemini if a key is configured.

## Interaction 4: Guardrail Design

**Prompt idea used:**

> How can a RAG assistant decide when it should refuse to answer?

**Useful result:**

The AI suggested using simple checks: no results, low confidence, or weak matched terms.

**How I used it:**

I implemented explicit refusal logic in `guardrails.py`. Unsupported questions produce: "I do not know based on the provided project documentation."

## Interaction 5: Testing and Evaluation

**Prompt idea used:**

> Create a small evaluation harness for a documentation assistant that tests normal questions and one unsupported question.

**Useful result:**

The AI suggested storing evaluation inputs in JSON and printing a pass/fail summary.

**How I used it:**

I created `evaluation/questions.json` and `evaluate.py`. The harness tests answer terms, confidence, and guardrail behavior.
