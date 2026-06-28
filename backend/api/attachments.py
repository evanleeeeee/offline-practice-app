import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from backend.config import ATTACHMENTS_DIR

router = APIRouter(prefix="/api/attachments", tags=["attachments"])

MAX_BYTES = 5 * 1024 * 1024
ALLOWED = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
}


@router.post("/upload")
async def upload_attachment(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED:
        raise HTTPException(415, "仅支持 JPG/PNG/GIF/WebP 图片")
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "图片不能超过 5MB")
    ext = ALLOWED[file.content_type]
    filename = f"{uuid.uuid4().hex}{ext}"
    dest = ATTACHMENTS_DIR / filename
    dest.write_bytes(data)
    return {
        "url": f"/api/attachments/{filename}",
        "filename": filename,
        "size": len(data),
    }


@router.get("/{filename}")
def get_attachment(filename: str):
    safe = Path(filename).name
    if safe != filename or ".." in filename:
        raise HTTPException(400, "非法文件名")
    path = ATTACHMENTS_DIR / safe
    if not path.is_file():
        raise HTTPException(404, "文件不存在")
    return FileResponse(path)
