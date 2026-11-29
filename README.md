# hippocampus 🧠

I'm building a production-quality **RAG (Retrieval-Augmented Generation)** system from scratch to understand how it works under the hood, beyond what a framework hides from you. I'm not using LangChain or LlamaIndex: every piece is written by hand so I can see what it does and measure it.

The main thing I want to figure out is when a **knowledge graph** beats plain **vector search**, so the project runs both:

- **Vector retrieval** (Qdrant): finds passages that are *semantically similar* to the question.
- **Graph retrieval** (Neo4j): follows *explicit relationships* between entities extracted from the corpus.

Then I benchmark vector, graph and hybrid retrieval against each other on a labelled multi-hop QA dataset, instead of going by gut feel.

> Why the name: the hippocampus is the part of the brain that links new memories to existing
> ones. Vector search retrieves memories by similarity. A knowledge graph adds the links between them.

## Quickstart

```bash
cp .env.example .env
make install     # uv sync + pre-commit hooks
make up          # Qdrant + Neo4j via docker compose
make health      # verify both are reachable
make check       # lint + typecheck + unit tests
```

UIs: Qdrant dashboard at http://localhost:6333/dashboard, Neo4j browser at http://localhost:7474.

## Roadmap

| Step | Topic | Status |
|---|---|---|
| 0 | Scaffold: tooling, config, infra, CI | ✅ |
| 1 | Ingestion: loading, cleaning, hashing, idempotent re-ingest | ⏳ |
| 2 | Chunking strategies | |
| 3 | Embeddings + vector store | |
| 4 | Baseline RAG with citations | |
| 5 | Evaluation harness | |
| 6 | Hybrid search, reranking, query rewriting | |
| 7 | Knowledge graph construction | |
| 8 | Graph retrieval (local / global / text-to-Cypher) | |
| 9 | Benchmark: vector vs graph vs hybrid | |
| 10 | Production hardening: API, caching, tracing, guardrails | |

I keep notes for each step in [`docs/`](docs/): what I learned, why I picked what I picked, and the questions I still have.

## Layout

```
src/hippocampus/   library code (grows by one package per step)
tests/             unit tests; `-m integration` tests need `make up`
docs/              per-step design notes
```
