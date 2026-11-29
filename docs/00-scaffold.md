# 00: Project setup

Before writing any RAG code I wanted the project set up the way a real service would be: reproducible installs, typed config, structured logs, health checks and CI. None of it is RAG-specific, but I'd rather have it from the start than bolt it on later.

## The big picture

This is my mental model of what I'm building, based on what I've read so far:

```
                ┌──────────── offline: indexing pipeline ────────────┐
 raw docs ──▶ load ──▶ clean ──▶ chunk ──▶ embed ──▶ Qdrant (vectors + BM25)
                                   │
                                   └──▶ LLM extract entities/relations ──▶ resolve ──▶ Neo4j

                ┌──────────── online: query pipeline ────────────────┐
 question ──▶ rewrite ──▶ retrieve (vector | graph | hybrid) ──▶ rerank ──▶ LLM answer + citations
                                                                              │
                                                     eval harness ◀───────────┘
```

The thing that clicked for me: "a RAG system" is really **two separate pipelines** with very different constraints.

| | Indexing (offline) | Query (online) |
|---|---|---|
| What matters | throughput, cost, correctness | latency (p95), relevance |
| How it fails | silently: bad data poisons every later answer | loudly: slow or wrong answers |
| How you scale it | batching, parallelism, incremental updates | caching, ANN index tuning, fewer LLM calls |

The indexing side looks scarier to me. A bug there doesn't crash anything; it just makes answers quietly worse.

## Choices and why

### `uv` for dependencies
It's fast, and `uv.lock` pins every version, including the packages my dependencies pull in. CI runs `uv sync --locked`, which **fails if the lockfile is out of date**, so CI always tests exactly what I tested locally.
*Also considered:* Poetry (similar guarantees, slower) and pip + requirements.txt (no real lock on the packages your dependencies pull in unless you add pip-tools).

### `pydantic-settings` for config ([`config.py`](../src/hippocampus/config.py))
- **Validated at startup.** `HIPPO_ENV=staging` fails immediately instead of halfway through a long ingest.
- **`SecretStr`** for passwords and keys, so they never show up in logs, reprs, or `hippo config` output.
- Env vars override `.env`, which overrides the defaults, so the same code runs locally and in a container with different env.

### Structured logging with `structlog` ([`logs.py`](../src/hippocampus/logs.py))
Logging `log.info("retrieval.done", retriever="graph", k=10, latency_ms=41)` instead of `f"graph took {ms}ms"` means each log line in prod is a JSON object I can actually query, e.g. "p95 latency by retriever". I expect to lean on this a lot when comparing vector and graph retrieval.

### Health checks ([`health.py`](../src/hippocampus/health.py))
I learned the difference between **liveness** (is the process alive? If not, restart it) and **readiness** (are its dependencies reachable? If not, stop sending it traffic). If a liveness probe checks the database, a database blip restarts every instance at once, which turns a small problem into an outage. These checks are readiness checks and will back a `/readyz` endpoint later.

### Qdrant for vectors
- It supports **hybrid search natively**: dense and sparse (BM25/SPLADE) vectors in the same collection, fused on the server. I want to test hybrid search properly later.
- It **filters during the HNSW search** rather than afterwards. Filtering afterwards can return fewer than k results when the filter is strict; filtering during the search avoids that.
- It's a single binary and easy to run locally.

*Other options I looked at:*
- **pgvector:** "you already run Postgres", with transactions shared with app data. I'm not sure how it holds up at scale or for hybrid search, and I might add it as a second backend to compare.
- **Pinecone:** fully managed, but you're locked into the vendor.
- **Weaviate and Milvus:** similar tier to Qdrant.
- **FAISS:** a library, not a database. There's no persistence, filtering or updates, and only one process can use it.

### Neo4j for the knowledge graph
It's the most common property-graph database. Its query language, Cypher, seems to be the one LLMs write best, which matters if I try text-to-Cypher. The GDS plugin has Leiden community detection, which Microsoft's GraphRAG uses for its "global" summaries.
*Other options:* Memgraph (Cypher-compatible, in-memory), Neptune (managed), and plain Postgres with recursive CTEs, which is probably fine for shallow hops.

### Quality gates
- **ruff** for lint and format, run in a pre-commit hook and in CI. Its `S` (bandit) rules catch things like hardcoded secrets.
- **mypy --strict**, because RAG code passes a lot of dicts and strings around, and I'd like the type checker to catch me passing chunk text where a doc id should go.
- **Two kinds of test:** unit tests run anywhere. Integration tests (`-m integration`) need `make up`, and CI runs them against real containers.

## Open questions for later
- How much does HNSW tuning (`m`, `ef_construct`, `ef`) actually matter at this corpus size? I suspect not much, but I want to measure it.
- When is a graph DB worth the extra moving part versus storing relations next to the vectors?
- Is it worth adding pgvector as a second backend just for the comparison?
