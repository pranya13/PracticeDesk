# Evaluation and reviewer walkthrough
Actual automated run: see test-output.txt. Four pytest functions contain multiple assertions. No screenshots or live deployment claims are fabricated.

| Input / action | Expected | Observed in automated tests |
|---|---|---|
| Selectable text invoice | 3 items, total 11890 | Pass |
| PNG scanned invoice | OCR text and review warning | Pass; exact field accuracy not asserted |
| GST register | 173 table rows | Pass; individual cell accuracy not asserted |
| Same bytes twice | Same document, duplicate flag | Pass |
| Query before new job completes | Existing Ready document available | Pass, sequential API check; simultaneous load not measured |
| Damaged PDF | Failed, other jobs continue | Pass |
| Simulated transient failure + retry | Ready after retry | Pass |
| Repeated query and new index | HIT then MISS | Pass |
| Cross-firm document and original URL | 403 | Pass |
| Unassigned same-firm workspace | 403 | Pass |
| Long agreement query | Page 13, 14 calendar days in evidence | Pass; synthesized answer not asserted |
| Spaceship password | No-answer | Pass for this question only |
| Different workspace history | Empty | Pass |

## Manual demo (pending)
1. Seed accounts; sign in as owner-a. Upload Juniper folder to Juniper, Meridian folder to Meridian, OCR folder to OCR workspace. Owner-b uploads Cedar folder. Capture active firm/client and statuses.
2. Inspect text and scanned invoices, export JSON, compare totals, handwriting warnings and original page. Inspect 173-row register. Compare actual fields with originals; record OCR errors rather than silently correcting.
3. Ask Juniper who supplied steel stock, timber and safety shoes and timber GSTIN. Ask Meridian who supplied steel, manufactured it and manufacturer's GSTIN. Verify separate registration and invoice citations. Ask Cedar claim deadline for delayed temperature-controlled shipment and whether notice changes it; page 13 of agreement is relevant. Ask unsupported question. Record actual results, including failures.
4. Upload a new file while querying an existing one; repeat query before and after Ready. Upload duplicate, then same filename with changed bytes. Upload damaged PDF; simulate transient failure with a different valid file, retry. Capture status and cache.
5. Use separate browser sessions for both firms and accountant-a. Copy Meridian original link into accountant-a session and firm B session; expect 403. Switch client and confirm chat history changes. Query firm A while firm B uploads. Capture actual evidence.
6. Verify deployed URL in incognito; record commit SHA, actual host persistence and limitations. Optional LLM requires configured key; test separately.

Next improvement: layout-aware OCR with region-level confidence and human correction, then stronger grounded retrieval/answer validation. Current fallback is evidence retrieval, not guaranteed complete answers. The original brief requires more robust handwriting and unfamiliar layout handling than this prototype has demonstrated.

## Revision verification
- Actual concurrent worker test: pause extraction in a separate thread, verify Processing status and successful search of a previously Ready document in another firm; release worker and verify Ready. Passed.
- Restart recovery: simulate interrupted persisted Processing state, enter application lifespan and verify reprocessing to Ready. Passed. This is a simulated interruption, not an OS kill test.
- Additional cross-firm original, extraction, history and chat denial checks. Passed.
- Rotated JPEG: vendor and invoice number present, low-confidence token bounding boxes emitted. Passed. Exact handwritten text and GSTIN character accuracy remain unverified.
- Numeric citation range validation added for optional model output; live API not exercised.
- Public hosting, browser screenshots, live model answers and full fixture answer correctness remain pending. No fabricated screenshots or results.
