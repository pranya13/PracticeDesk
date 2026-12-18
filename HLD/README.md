# High-level design
## Prototype
```mermaid
flowchart LR
 U[Browser] --> A[FastAPI session and access checks]
 A --> D[(SQLite: firm/client scoped records and files)]
 D --> W[Single background worker]
 W --> E[Native PDF / OCR / tables]
 E --> D
 A --> R[Ranked passage retrieval and scoped cache]
 R --> D
 R --> L[Optional text LLM]
 R --> U
```
Firm is the tenant; client is a nested boundary. Membership and assignment are checked before document, chat, export and original access. Upload writes bytes and queued job in one transaction; worker publishes result and Ready atomically. SQLite WAL allows reads while jobs process. Single worker alternates firms when possible; OCR timeout per orientation 25s. Original bytes and jobs survive restart on persistent volume.
## Production proposal (not provisioned)
Assume 5,000 accountants, 500 concurrent, 10,000 docs/day averaging 4 pages, 20% OCR, 50,000 questions/day. Average upload 0.12/s, peak 2/s; query average 0.58/s, peak 15/s. At 5 seconds per OCR page, 8,000 pages/day need 11.1 worker-hours/day; peak 2 docs/s x 4 x 20% x 5 = 8 concurrent OCR slots, plan 12 with headroom. At 2 MB/doc, 20 GB/day raw, 600 GB/month before retention. These are assumptions, not benchmarks.
Scale stateless API, extraction workers and retrieval independently. Replace SQLite with PostgreSQL and object storage; use durable queue with leases, transactional outbox, idempotency keys, per-tenant concurrency quotas and round-robin scheduling. Separate native and OCR queues; bound pages, pixels, request size, timeouts and retries. Index with tenant-scoped full-text and optional vector search; version snapshots and atomically publish. Monitor queue depth, oldest job age, p95 processing and query latency, failures by stage, OCR utilization, cache hits, model errors and per-tenant costs. Alert when oldest job exceeds 5 minutes or p95 query exceeds 3 seconds (proposed thresholds). Use exponential backoff, circuit breakers, dead-letter queue, extractive fallback and visible partial availability. Encrypt storage, TLS, backups, restore drills, retention and audit logging. OCR only when needed; avoid embedding entire documents repeatedly; use lexical search first, bounded LLM context and quotas. Object storage cheaper than database BLOBs; vector indexes increase storage and operational cost. Production changes require load and security tests.
