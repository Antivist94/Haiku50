import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("[ERROR] OPENAI_API_KEY is not set", file=sys.stderr)
        sys.exit(1)
    print("Haiku50 backend started")
    yield


app = FastAPI(title="Haiku50", version="1.0.0", lifespan=lifespan)

# Serve static frontend if the directory exists
frontend_path = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_path.is_dir():
    from fastapi.staticfiles import StaticFiles

    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")

from app.routes import router

app.include_router(router)
