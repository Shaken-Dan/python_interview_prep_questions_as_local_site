# Python Interview Questions – FastAPI Web App

Simple FastAPI web application for practicing Python interview questions.  
Questions are stored in a Markdown file and rendered with syntax highlighting; the UI is a two‑column layout (left – list of questions grouped by topic/subtopic, right – selected question & answer).

---

## ✅ Features

- **FastAPI backend**
  - Serves HTML via Jinja2 templates
  - Simple REST API for listing questions and fetching a single question
- **Markdown–based content**
  - All questions stored in `data/questions.md`
  - Parsed at startup into structured models
  - Answers rendered to HTML with Pygments highlighting
- **Interactive frontend**
  - Left sidebar: searchable list of questions grouped by topic/subtopic
  - Right pane: full question & answer with code highlighting
  - Resizable divider between sidebar and content
- **Docker‑ready**
  - `Dockerfile` for image build
  - `docker-compose.yml` for easy local run with reload

---

## 📦 Local development (without Docker)

Requirements:
- Python 3.10+ (3.11 recommended)
- `pip`

```bash
git clone <your-repo-url>
cd python_interview_site

pip install -r requirements.txt

uvicorn app.main:app --host 0.0.0.0 --port 8888 --reload
```

Then open: `http://localhost:8888`

---

## 🐳 Running with Docker

### Build & run with plain Docker

```bash
cd python_interview_site

# build image
docker build -t python-interview-app .

# run container (host 8000 → container 8888)
docker run -p 8000:8888 python-interview-app
```

Open: `http://localhost:8000`

### Run with docker-compose (recommended for dev)

`docker-compose.yml` already configured:

```bash
cd python_interview_site

# first time / after Dockerfile changes
docker compose up --build

# next runs
docker compose up
```

- Container runs FastAPI on port `8888`
- Port mapping: host `8000` → container `8888`  
  Open: `http://localhost:8000`
- Source code is mounted into the container (`.:/app`), so changes in code auto‑reload via `uvicorn --reload`.

---

## 🧱 Project structure

```text
app/
  core/
    config.py           # settings (Pydantic)
  routers/
    questions.py        # API endpoints (/api/...)
  schemas/
    questions.py        # Pydantic models (Question, Topic, etc.)
  services/
    parser.py           # parsing data/questions.md + pygments CSS
  static/
    style.css           # styles for the UI
    script.js           # frontend logic (left list + right details)
  templates/
    index.html          # main page template
  main.py               # FastAPI app, lifespan, routing

data/
  questions.md          # all questions & answers in Markdown
  README.md             # original questions source docs

Dockerfile              # image build description
docker-compose.yml      # compose config for local dev
requirements.txt        # Python dependencies
tests/                  # (placeholder for tests)
```

---

## 🔌 Key API endpoints

All under `/api`:

- `GET /api/questions` – list of all questions (optionally filtered by `topic`/`subtopic`)
- `GET /api/questions/{id}` – single question by id

These are consumed by `app/static/script.js` for the frontend (sidebar list + details view).

---

## 🧪 Tests

Basic test tooling is installed (pytest, httpx, pytest‑asyncio), but tests are not yet implemented.

Run tests (when added):

```bash
pytest
```

---

## 📄 License

All material for this project is taken from open source: https://github.com/yakimka/python_interview_questions

Author: ShD 