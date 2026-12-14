# Qdrant: vector database

A vector database stores **vectors** (lists of numbers) with a small payload, and finds the
vectors **nearest** to a query vector. When an embedding model turns text or images into
vectors, "near" means "similar in meaning", so you can search by meaning instead of by exact words.

**Use it for:** semantic search, "more like this" recommendations, finding duplicates,
retrieval for AI assistants (RAG).
**Think twice when:** you need exact matches, totals or transactions. A vector search always
returns the nearest results, even when none of them is a good match.

## Try it

```
docker compose up -d qdrant
uv run --group playground python playground/qdrant/demo.py
```

Dashboard: http://127.0.0.1:6333/dashboard (it asks for QDRANT_API_KEY from .env).

**Important:** the demo uses tiny 3-number vectors that we wrote by hand
(how much a project is about [software, hardware, data]). Real embeddings come from a model
and have hundreds of numbers. The idea is the same; the hand-made numbers only make it visible.

## Questions to answer

1. The demo asks for projects near "a data-heavy software project". Change the query vector
   and predict the result before you run it.
2. Why can a vector search not answer "how many projects are Completed?" well?
