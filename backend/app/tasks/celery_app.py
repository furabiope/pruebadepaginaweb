import os
from celery import Celery
from sqlalchemy.future import select
from app.core.db import async_session
from app.models.file import FileRecord
from app.services.processor import run_processor

celery_app = Celery(
    "tasks",
    broker=os.getenv("REDIS_URL", "redis://redis:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://redis:6379/0"),
)

@celery_app.task(bind=True, name="process_excel")
def process_excel_task(self, file_id: int):
    async def _inner():
        async with async_session() as db:
            rec = await db.get(FileRecord, file_id)
            if not rec:
                return
            rec.status = "processing"
            await db.commit()
            try:
                out_path = run_processor(rec.saved_path)
                rec.result_path = out_path
                rec.status = "done"
            except Exception as e:
                rec.status = "error"
                rec.error_msg = str(e)
            await db.commit()
    import asyncio
    asyncio.run(_inner())