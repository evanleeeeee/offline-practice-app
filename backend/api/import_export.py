from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.import_export import ImportConfirmRequest, ImportConfirmResult, ImportPreviewResult
from backend.services.import_excel import build_template_workbook, import_rows, parse_excel_bytes

router = APIRouter(prefix="/api/import", tags=["import"])


@router.get("/template")
def download_template():
    content = build_template_workbook()
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=import_template.xlsx"},
    )


@router.post("/excel/preview", response_model=ImportPreviewResult)
async def preview_excel(file: UploadFile = File(...)):
    content = await file.read()
    return parse_excel_bytes(content)


@router.post("/excel/confirm", response_model=ImportConfirmResult)
def confirm_import(data: ImportConfirmRequest, db: Session = Depends(get_db)):
    valid_rows = [r for r in data.rows if r.valid]
    result = import_rows(db, valid_rows)
    return ImportConfirmResult(**result)
