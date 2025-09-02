import uuid, os
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.future import select
from sqlalchemy import desc
from app.core.db import async_session, engine
from app.models.file import FileRecord, Base
from app.tasks.celery_app import process_excel_task

router = APIRouter()

@router.post("/upload", response_model=dict)
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(400, "Solo se aceptan archivos Excel")
    uid = uuid.uuid4().hex
    os.makedirs("/app/uploads/input", exist_ok=True)
    os.makedirs("/app/uploads/output", exist_ok=True)
    in_path = f"/app/uploads/input/{uid}_{file.filename}"
    with open(in_path, "wb") as f:
        f.write(await file.read())
    async with async_session() as db:
        record = FileRecord(original_name=file.filename, saved_path=in_path)
        db.add(record)
        await db.commit()
        await db.refresh(record)
    task = process_excel_task.delay(record.id)
    async with async_session() as db:
        record.celery_task_id = task.id
        await db.commit()
    return {"file_id": record.id, "task_id": task.id}

@router.get("/status/{file_id}", response_model=dict)
async def status(file_id: int):
    async with async_session() as db:
        res = await db.get(FileRecord, file_id)
        if not res:
            raise HTTPException(404, "Archivo no encontrado")
        return {"id": res.id, "status": res.status, "result_path": res.result_path, "error_msg": res.error_msg}

@router.get("/download/{file_id}")
async def download(file_id: int):
    async with async_session() as db:
        res = await db.get(FileRecord, file_id)
        if not res or not res.result_path:
            raise HTTPException(404, "Resultado no disponible")
        return FileResponse(res.result_path, filename=os.path.basename(res.result_path))

@router.get("/list")
async def list_files():
    async with async_session() as db:
        stmt = select(FileRecord).order_by(desc(FileRecord.created_at))
        rows = (await db.execute(stmt)).scalars().all()
        return rows