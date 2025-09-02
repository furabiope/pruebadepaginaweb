from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.files import router as files_router

app = FastAPI(title="ProcesaArchivos API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(files_router, prefix="/api")