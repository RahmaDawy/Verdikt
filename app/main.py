"""HTTP layer: routes, request limits and static files."""
import os
import threading
import time
from collections import defaultdict, deque
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from langchain_openai import ChatOpenAI

from .court import Court, CourtError
from .notes import LocalEmbeddings, NoteIndex, load_notes
from .recordings import available, load_recording
from .schemas import DefenseRequest, Lang, ProsecutionRequest, QuestionRequest, VerdictRequest

# An explicit path: by default load_dotenv() also searches the parent folders.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
MAX_BODY_BYTES = 64_000

app = FastAPI(title="AI Idea Court", docs_url=None, redoc_url=None, openapi_url=None)


def setting(name: str, default: str) -> str:
    return os.getenv(name, "").strip() or default


def model_name() -> str:
    return setting("CHAT_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b")


def build_court(with_notes: bool = True) -> Court:
    # CHAT_API_KEY_NAME says which variable holds the key.
    key = os.getenv(setting("CHAT_API_KEY_NAME", "NVIDIA_API_KEY"), "").strip()
    if not key:
        raise CourtError("no_key", 503)
    base_url = setting("CHAT_BASE_URL", "https://integrate.api.nvidia.com/v1")
    # NVIDIA's models think out loud by default, which is slow. Other services reject this option.
    extra = {"chat_template_kwargs": {"enable_thinking": False}} if "nvidia.com" in base_url else None
    llm = ChatOpenAI(model=model_name(), base_url=base_url, api_key=key,
                     timeout=90, max_retries=0, max_tokens=3000, extra_body=extra,
                     temperature=float(setting("CHAT_TEMPERATURE", "0.3")))
    index = NoteIndex(load_notes(), LocalEmbeddings()) if with_notes else None
    return Court(llm, index)


@lru_cache
def get_court() -> Court:
    return build_court()


class RateLimiter:
    """Sliding one-hour window per IP, kept in memory."""

    def __init__(self, limit: int, window: float = 3600):
        self.limit, self.window = limit, window
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, ip: str) -> bool:
        now = time.monotonic()
        with self._lock:
            if len(self._hits) > 5000:
                for key in [k for k, v in self._hits.items() if not v or now - v[-1] > self.window]:
                    del self._hits[key]
            hits = self._hits[ip]
            while hits and now - hits[0] > self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True


limiter = RateLimiter(int(os.getenv("RATE_LIMIT_PER_HOUR", "40")))


def client_ip(request: Request) -> str:
    # The site runs on this computer only, so forwarded headers are never trusted.
    return request.client.host if request.client else "unknown"


def limit_requests(request: Request) -> None:
    if not limiter.allow(client_ip(request)):
        raise CourtError("rate_limited", 429)


def _error(code: str, status: int) -> JSONResponse:
    return JSONResponse({"error": code}, status_code=status)


@app.exception_handler(CourtError)
async def court_error(_: Request, exc: CourtError):
    return _error(exc.code, exc.status)


@app.exception_handler(RequestValidationError)
async def input_error(_: Request, exc: RequestValidationError):
    return _error("invalid_input", 422)


@app.middleware("http")
async def guard(request: Request, call_next):
    if request.method == "POST":
        length = request.headers.get("content-length", "")
        if not length.isdigit() or int(length) > MAX_BODY_BYTES:
            return _error("invalid_input", 413)
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; img-src 'self' data: blob:; "
        "frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


api = {"dependencies": [Depends(limit_requests)]}


@app.post("/api/prosecution", **api)
def prosecution(req: ProsecutionRequest, court: Court = Depends(get_court)):
    return court.prosecute(req)


@app.post("/api/defense", **api)
def defense(req: DefenseRequest, court: Court = Depends(get_court)):
    return court.defend(req)


@app.post("/api/question", **api)
def question(req: QuestionRequest, court: Court = Depends(get_court)):
    return court.question(req)


@app.post("/api/verdict", **api)
def verdict(req: VerdictRequest, court: Court = Depends(get_court)):
    return court.verdict(req)


@app.get("/api/recordings")
def recordings():
    """Languages that have a saved real trial. Works without an API key."""
    return available()


@app.get("/api/recordings/{lang}")
def recording(lang: Lang):
    saved = load_recording(lang)
    if saved is None:
        raise CourtError("no_recording", 404)
    return saved


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="static")
