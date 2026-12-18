# Low-level design
```mermaid
erDiagram
 FIRMS ||--o{ USERS : contains
 FIRMS ||--o{ CLIENTS : owns
 USERS ||--o{ ASSIGNMENTS : receives
 CLIENTS ||--o{ ASSIGNMENTS : grants
 CLIENTS ||--o{ DOCUMENTS : stores
 USERS ||--o{ SESSIONS : authenticates
 CLIENTS ||--o{ CHATS : scopes
 USERS ||--o{ CHATS : authors
```
See app.py init() for exact SQL schema. Documents contain bytes, SHA256, status, stage, attempts, result JSON and creation time. Unique(client,hash) enforces deduplication. Session tokens are random and stored hashed; passwords use salted scrypt. Cookie HttpOnly/SameSite Strict; Secure in HTTPS deployment. Every client route checks firm then assignment unless owner/admin. Document lookup additionally checks client. Chat history scoped to user and client. No client-supplied firm ID trusted.
```mermaid
sequenceDiagram
 participant B as Browser
 participant A as API
 participant D as Database
 participant W as Worker
 B->>A: Batch upload
 A->>D: Check access, hash, insert queued
 A-->>B: 202 stable IDs
 W->>D: Claim queued transaction
 W->>W: Extract and build passages
 B->>A: Search existing Ready docs
 A->>D: Read scoped Ready snapshot
 W->>D: Publish result + increment version
 B->>A: Poll status / search again
```
```mermaid
stateDiagram-v2
 [*] --> Queued
 Queued --> Processing
 Processing --> Ready
 Processing --> Failed
 Failed --> Queued: manual retry if attempts < 3
 Processing --> Queued: restart if attempts < 3
```
Extraction and indexing stage errors recorded. Retry clears result; publish is atomic; no partial search records. One process only; restart recovery assumes no other worker is alive. Cache stores ranked evidence, key firm/client/version/filter/normalized query/model, 128 entries, 300s TTL. New Ready increments version. Cache does not bypass access checks. Search ranks token overlap plus domain synonyms and clause specificity; not BM25. Passages use native text blocks and visual lines with neighboring context. Citations use document ID, page and text anchor; OCR anchors require original verification.
## API contracts
Interactive OpenAPI at /docs. JSON errors use detail. POST /api/signup and /login: email,password,firm (signup only); session cookie. POST /logout. GET /me returns firm, role, clients. POST /clients {name}; GET/POST /members {email,password,role,client}. GET /api/c/{client}/documents returns status list. POST /api/c/{client}/upload multipart files, optional simulate=true admin-only, returns 202 list of IDs/status/duplicate/errors. POST /api/c/{client}/d/{id}/retry. GET .../extraction returns pages, fields, line_items, tables, warnings, passages; .../original returns bytes. POST /api/c/{client}/chat {question,document_id} returns answer,evidence,cache,ready_documents. GET /api/c/{client}/history returns user-specific recent questions and results. 401 unauthenticated, 403 unauthorized, 404 unknown document, 409 invalid state. Missing values null. 
