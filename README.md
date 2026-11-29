# hippocampus 🧠

A production-grade **Retrieval-Augmented Generation** system built step by step. It runs two retrieval approaches side by side:

- **Vector retrieval** (Qdrant): finds passages that are *semantically similar* to the question.
- **Graph retrieval** (Neo4j): follows *explicit relationships* between entities extracted from the corpus.

It then benchmarks vector, graph and hybrid retrieval against each other on a labelled multi-hop QA dataset.

> The hippocampus is the part of the brain that links new memories to existing ones. Plain
> vector search retrieves memories by similarity. A knowledge graph adds the links between them.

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

Each step has a write-up in [`docs/`](docs/) that explains the concepts, the decisions made and the trade-offs.

## Layout

```
src/hippocampus/   library code (grows by one package per step)
tests/             unit tests; `-m integration` tests need `make up`
docs/              per-step design notes
```
