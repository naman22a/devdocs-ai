from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from server.api.routes.chat import router as chat_router
from server.api.routes.documents import router as documents_router
from server.database import create_db_tables

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_tables()
    yield


app = FastAPI(
    title="DevDocs AI",
    description="Ask questions about your technical documentation.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://devdocs.namanarora.xyz"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    documents_router,
    prefix="/api/v1",
)
app.include_router(
    chat_router,
    prefix="/api/v1",
)


@app.get("/")
async def root():
    return {"message": "DevDocs AI API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
