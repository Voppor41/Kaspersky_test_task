import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from celery.result import AsyncResult
from tasks.report_tasks import process_report_task
from core.config import settings
from infra.celery_app import celery_app
from docx import Document
import aiofiles

api_router = APIRouter(prefix="/public/report")


@api_router.post("/export")
async def export_report(file: UploadFile = File(...)):
    allowed_extensions = ('.txt', '.docx')
    if not file.filename.endswith(allowed_extensions):
        raise HTTPException(status_code=400, detail="Поддерживаются только .txt и .docx!")

    task_id = str(uuid.uuid4())
    file_ext = os.path.splitext(file.filename)[1] # Сохраняем оригинальное расширение (.txt или .docx)
    input_path = os.path.join(settings.UPLOAD_DIR, f"{task_id}{file_ext}")
    output_path = os.path.join("reports", f"report_{task_id}.xlsx")

    with aiofiles.open(input_path, "wb") as buffer:
        content = await file.read()
        await buffer.write(content)

    task = process_report_task.delay(input_path, output_path)

    return {
        "status": "Accepted",
        "task_id": task.id,
        "format": file_ext
    }


@api_router.get("/status/{task_id}")
def get_status(task_id: str):
    res = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "status": res.status,
        "result": res.result if res.ready() else None
    }