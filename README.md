# Practice Desk
A working single-instance accounting document intelligence prototype for UBI. FastAPI, SQLite WAL, vanilla browser UI, PyMuPDF/pdfplumber, Tesseract, optional OpenAI-compatible text LLM. No paid API required for extractive search. Synthetic fixtures supplied by UBI are included.

## Windows local setup
Install Python 3.11/3.12 and Tesseract OCR (add its installation directory to PATH; verify `tesseract --version`). In PowerShell in this folder:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DEMO_PASSWORD="Choose-A-Temporary-Password"
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m uvicorn app:app --port 8000
```
Open http://127.0.0.1:8000. Sign in as owner-a@demo.example or owner-b@demo.example with your chosen password. accountant-a@demo.example and client-a@demo.example only have Juniper access. Firm B has Cedar. Upload each fixture folder to the corresponding workspace. Alternatively register your own firm. API docs: /docs. Run tests: `.\.venv\Scripts\python.exe -m pytest -q`.
Optional LLM: set `$env:LLM_API_KEY="your-key"` before starting; default endpoint Gemini OpenAI compatibility, model gemini-2.5-flash; override LLM_URL and LLM_MODEL. No key is shipped. Only use synthetic/authorised data; enabling LLM sends retrieved passages to the configured provider. Without key the answer is extractive, not a conversational synthesis. Environment variables are read from process environment, not automatically from .env.

## Deployment
Docker local: `docker compose up --build -d`; open localhost:7860. Seed with `docker compose exec -e DEMO_PASSWORD=YOUR_TEMP_PASSWORD desk python seed.py` (avoid putting real secrets in shell history). Volume desk_data persists database and original bytes.
For public deployment use a Docker host with persistent volume mounted at /data, one replica and one Uvicorn worker. Example: create a public GitHub repo, push this folder, create a Docker web service on a hosting provider (e.g. Render), connect repo, set DATA_DIR=/data, SECURE_COOKIE=1, mount persistent disk /data, use host-provided PORT, deploy. If a persistent disk is not available on your free plan, use another host or explicitly disclose ephemeral storage; do not claim restart persistence on ephemeral hosting. Provider pricing/availability not verified. On a host with shell access run seed.py with DEMO_PASSWORD, or use public sign-up and create demo firms/members manually. Never publish reviewer passwords in repo. Verify URL in incognito, upload fixtures and run evaluation. A public URL is not included because deployment requires your account. Hugging Face Docker Spaces is another possible demo host (port 7860); free storage may be ephemeral. 

## Git and submission
`git init`, `git add .`, `git commit -m "Practice Desk MVP"`, `git branch -M main`, `git remote add origin YOUR_REPO_URL`, `git push -u origin main`, `git rev-parse HEAD`. Submit live URL, public repo URL, exact SHA, private temporary credentials, HLD/LLD and evaluation links via invitation form.

## Limits and honesty
15 MB/file, 60 PDF pages, 50 PDFs and 100 total files/workspace. One worker, one OCR task at a time, max three attempts, manual retry. SQLite BLOB storage is convenient but not production-scale; use a persistent disk. No PostgreSQL implementation in this version. OCR is English and may misread handwriting/GSTIN, with page-level review warnings; mixed image/text regions on the same page and multi-column reading order are not fully solved. Table extraction can preserve visual rows but some tables have merged cells; scanned rows are heuristic. Source anchors are text or whole-page review pointers, not precise crops. Optional LLM integration not tested with real credentials; extractive fallback may return relevant passages rather than a complete answer, and no-answer/party/conflict accuracy is imperfect. No invitation email, billing, password reset, deletion, or production-grade rate limiting. No browser automation or live deployment verified. Do not present this as fully production-ready. See evaluation for actual checks. AI-assisted implementation generated with ChatGPT; libraries and optional Gemini API disclosed above.

## Revision: faster reviewer setup
After setting `DEMO_PASSWORD` and running `python seed.py`, optionally run `python demo_seed.py` to queue all supplied fixtures in their matching demo workspaces. Start the server and wait for processing. The damaged fixture is expected to fail. This command is idempotent. On a public HTTPS deployment set `SECURE_COOKIE=1`, use a persistent `/data` volume and exactly one server worker. Never publish the demo password or API key in the repository.

OCR now includes low-confidence token locations in rotated OCR-image pixel coordinates, with image dimensions and rotation. These are review hints, not verified handwriting transcription. Model responses with missing or out-of-range numeric citations are rejected in favor of extractive fallback; this does not verify semantic entailment.
