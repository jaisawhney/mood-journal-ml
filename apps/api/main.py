from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import HTTPException, status

BASE_DIR = Path(__file__).resolve().parents[2]
MODELS_DIR = BASE_DIR / "artifacts" / "models"
WEB_DIST_DIR = BASE_DIR / "apps" / "web" / "dist"

MODELS_DIR.mkdir(parents=True, exist_ok=True)
(WEB_DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Emotion Classification Server",
    description="Static server for the web app and model artifacts.",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.mount(
    "/api/models",
    StaticFiles(directory=MODELS_DIR, html=False),
    name="models",
)

app.mount(
    "/assets",
    StaticFiles(directory=WEB_DIST_DIR / "assets", html=False),
    name="assets",
)


@app.get("/")
def read_index():
    index_file = WEB_DIST_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")


# serve index.html for unknown routes
@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    index_file = WEB_DIST_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
