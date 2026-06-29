from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.api import attachments, import_export, practice_exam, questions, settings, statistics, subjects, wrong_book
from backend.config import STATIC_DIR
from backend.database import init_db
from backend.services.seed import seed_default_subjects


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    from backend.database import SessionLocal

    db = SessionLocal()
    try:
        seed_default_subjects(db)
    finally:
        db.close()
    yield


app = FastAPI(title="本地刷题软件", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(subjects.router)
app.include_router(attachments.router)
app.include_router(questions.router)
app.include_router(import_export.router)
app.include_router(practice_exam.router)
app.include_router(wrong_book.router)
app.include_router(statistics.router)
app.include_router(settings.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "static_dir": str(STATIC_DIR), "static_ready": _index_path().exists()}


def _index_path() -> Path:
    return STATIC_DIR / "index.html"


def _serve_index():
    index = _index_path()
    if not index.is_file():
        raise HTTPException(
            status_code=503,
            detail="前端未构建，请在开发机运行 build.bat 后再使用 start.bat",
        )
    return FileResponse(index)


@app.get("/")
async def root():
    return _serve_index()


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    icon = STATIC_DIR / "favicon.ico"
    if icon.is_file():
        return FileResponse(icon)
    raise HTTPException(status_code=404, detail="Not Found")


# 静态资源（Vite 构建产物）
_assets_dir = STATIC_DIR / "assets"
if _assets_dir.is_dir():
    app.mount("/assets", StaticFiles(directory=_assets_dir), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
async def spa_fallback(full_path: str):
    if full_path.startswith("api") or full_path.startswith("assets"):
        raise HTTPException(status_code=404, detail="Not Found")
    target = STATIC_DIR / full_path
    if target.is_file():
        return FileResponse(target)
    return _serve_index()
