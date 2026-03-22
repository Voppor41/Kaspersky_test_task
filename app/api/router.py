import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from celery.result import AsyncResult
from tasks.report_tasks import process_report_task
from core.config import settings
from infra.celery_app import celery_app

api_router = APIRouter(prefix="/public/report")


@api_router.post("/export")
async def export_report(file: UploadFile = File(...)):

    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="Только .txt файлы!")


    task_id = str(uuid.uuid4())
    input_path = os.path.join(settings.UPLOAD_DIR, f"{task_id}.txt")
    output_path = os.path.join("reports", f"report_{task_id}.xlsx")

    os.makedirs("reports", exist_ok=True)

    with open(input_path, "wb") as buffer:
        while content := await file.read(1024 * 1024):
            buffer.write(content)


    process_report_task.delay(input_path, output_path)
    task = process_report_task.delay(input_path, output_path)

    return {
        "status": "Accepted",
        "task_id": task.id,  # ВОТ ТУТ ИЗМЕНЕНИЕ
        "message": "Файл обрабатывается. Результат будет в папке reports.",
        "expected_file": os.path.basename(output_path)
    }


@api_router.get("/status/{task_id}")
def get_status(task_id: str):
    # celery_app — это твой объект из infra/celery_app.py
    res = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "status": res.status,
        "result": res.result if res.ready() else None
    }