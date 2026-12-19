from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl
from app.scanner import scan_website

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="SiteSentry API",
    description="A lightweight website health and broken-link scanner.",
    version="1.0.0",
)

class ScanRequest(BaseModel):
    url: HttpUrl
    max_links: int = 30

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "SiteSentry"}

@app.post("/api/scan")
def scan(payload: ScanRequest):
    if not 1 <= payload.max_links <= 100:
        raise HTTPException(status_code=422, detail="max_links must be between 1 and 100")
    try:
        return scan_website(str(payload.url), payload.max_links)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Scan failed: {exc}")

@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
