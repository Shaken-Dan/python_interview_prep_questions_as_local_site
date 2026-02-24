from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.core.config import settings, QUESTIONS_FILE_PATH
from app.routers import questions
from app.services.parser import load_questions, get_pygments_css

BASE_DIR = QUESTIONS_FILE_PATH.parent.parent / "app"


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs once at startup and once at shutdown.
    Parses questions.md and stores everything in app.state.
    """
    parsed_questions, parsed_topics = await load_questions()
    app.state.store = {
        "questions": parsed_questions,
        "topics": parsed_topics,
        "pygments_css": get_pygments_css(),
    }
    print(f"✅ Loaded {len(parsed_questions)} questions across {len(parsed_topics)} topics")
    yield
    # shutdown: nothing to clean up
    app.state.store.clear()


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)


# ── Middleware ────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_methods=["GET"],
    allow_headers=["*"],
)


# ── Static & Templates ────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(questions.router)


# ── Frontend route ────────────────────────────────────────────────────────────

@app.get("/")
async def index(request: Request):
    """Serve the main SPA page."""
    store = request.app.state.store
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "title": settings.APP_TITLE,
            "pygments_css": store["pygments_css"],
            "total_questions": len(store["questions"]),
            "total_topics": len(store["topics"]),
        },
    )
