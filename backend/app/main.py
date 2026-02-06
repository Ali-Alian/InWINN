from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from urllib.parse import unquote
from app.database import engine, Base
from app.routers import auth, projects, woods, designs, models, export, admin
from app.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Door Designer API", version="1.0.0")

# Standard CORS (Global)
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- THE FIX: Point to 'design' (lowercase) ---
design_path = Path(__file__).parent.parent / "design"

@app.api_route("/design/{file_path:path}", methods=["GET", "HEAD", "OPTIONS"])
async def serve_design_file(file_path: str):
    import logging
    logger = logging.getLogger(__name__)
    
    if not design_path.exists():
        logger.error(f"CRITICAL: Python cannot find folder at {design_path}")
        raise HTTPException(status_code=404, detail="Design directory not found")
    
    decoded_path = unquote(file_path)
    full_path = design_path / decoded_path
    
    if full_path.exists() and full_path.is_file():
        # --- MANUALLY FORCE CORS HEADERS ---
        # This overrides any middleware issues for these specific files
        response = FileResponse(str(full_path))
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, HEAD, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "*"
        return response
    
    logger.error(f"File not found: {full_path}")
    raise HTTPException(status_code=404, detail=f"File not found: {decoded_path}")

assets_path = Path(settings.ASSETS_DIR)
assets_path.mkdir(parents=True, exist_ok=True)
app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(woods.router, prefix="/api/woods", tags=["woods"])
app.include_router(designs.router, prefix="/api/designs", tags=["designs"])
app.include_router(models.router, prefix="/api/models", tags=["models"])
app.include_router(export.router, prefix="/api/export", tags=["export"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the Door Designer API"}