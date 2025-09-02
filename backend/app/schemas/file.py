from pydantic import BaseModel
from datetime import datetime

class FileOut(BaseModel):
    id: int
    original_name: str
    status: str
    result_path: str | None
    created_at: datetime

    class Config:
        orm_mode = True