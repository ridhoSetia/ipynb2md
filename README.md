# ipynb2md

Self-hosted web app and API to convert Jupyter Notebook (`.ipynb`) and PDF (`.pdf`) files into clean, token-efficient Markdown so AI assistants can read them easily.

## Features

- **Jupyter Notebook (`.ipynb`) to Markdown**:
  - Strips bulky base64 image payloads (`image/png`, `image/jpeg`, `image/svg+xml`, etc.) so they don't flood LLM context windows.
  - Truncates excessively long cell outputs with a configurable line limit.
  - Strips ANSI escape codes from error tracebacks.
  - Uses collision-safe Markdown code fences (` ``` ` / ` ```` `) with automatic kernel language detection.
- **PDF (`.pdf`) to Markdown**:
  - Powered by `pymupdf4llm` for clean headings, lists, tables, and multi-column text extraction.
  - Skips cover page and strips header/footer text & repeating header/footer images by default.
  - Extracts and compresses images (`JPEG`, `96 DPI`, max `1024px`) as sequential files (`images/img1.jpg`, `images/img2.jpg`, ...) linked cleanly in Markdown (`![img1](images/img1.jpg)`).
  - One-click **Download `.zip`** bundling the `.md` file + `images/` folder (`/api/convert/zip`).
  - Optional page markers (`<!-- Page N -->`), max page limit, and document metadata header.
- **Homelab Ready**:
  - Lightweight `python:3.12-slim` Docker image running as non-root user.
  - Built-in `/health` endpoint and Docker `HEALTHCHECK`.
  - Both a responsive Web UI and REST API (`/api/convert` & `/api/convert/raw`).

## Quick Deploy (Docker Compose)

```bash
docker compose up -d --build
```

Open `http://<your-homelab-ip>:8000` in your browser.

## API Usage (CLI / Automation)

Convert a notebook or PDF directly to a `.md` file using `curl`:

```bash
curl -s -F "file=@notebook.ipynb" http://localhost:8000/api/convert/raw > notebook.md
curl -s -F "file=@paper.pdf" http://localhost:8000/api/convert/raw > paper.md
```

Or get JSON with conversion stats:

```bash
curl -s -F "file=@notebook.ipynb" -F "strip_base64_images=true" http://localhost:8000/api/convert
```

## Local Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Run tests:

```bash
python3 -m unittest discover -s tests -v
```
