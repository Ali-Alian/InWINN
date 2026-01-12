from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from urllib.parse import unquote
from app.database import engine, Base
from app.routers import auth, projects, woods, designs, models, export, admin
from app.config import settings

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Door Designer API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for assets
# __file__ is at /app/app/main.py, so Design is at /app/Design (parent.parent, not parent.parent.parent)
design_path = Path(__file__).parent.parent / "Design"

# Custom route to handle files with spaces in paths - must be defined before other routes
@app.api_route("/Design/{file_path:path}", methods=["GET", "HEAD"])
async def serve_design_file(file_path: str):
    import logging
    logger = logging.getLogger(__name__)
    
    if not design_path.exists():
        raise HTTPException(status_code=404, detail="Design directory not found")
    
    # FastAPI already URL-decodes the path parameter
    # But the path might still have encoded parts, so decode it
    decoded_path = unquote(file_path)
    full_path = design_path / decoded_path
    
    # #region agent log
    log_data = {
        'location': 'main.py:serve_design_file',
        'message': 'Serving design file',
        'data': {
            'file_path': file_path,
            'decoded_path': decoded_path,
            'full_path': str(full_path),
            'design_path': str(design_path),
            'exists': full_path.exists(),
            'is_file': full_path.is_file() if full_path.exists() else False
        },
        'timestamp': int(__import__('time').time() * 1000),
        'sessionId': 'debug-session',
        'runId': 'run1',
        'hypothesisId': 'A'
    }
    try:
        with open('/.cursor/debug.log', 'a') as f:
            import json
            f.write(json.dumps(log_data) + '\n')
    except:
        pass
    # #endregion agent log
    
    # Security: ensure the path is within the design directory
    try:
        resolved_full = full_path.resolve()
        resolved_design = design_path.resolve()
        resolved_full.relative_to(resolved_design)
    except (ValueError, AttributeError) as e:
        logger.error(f"Path security check failed: {e}")
        raise HTTPException(status_code=403, detail="Access denied")
    
    if full_path.exists() and full_path.is_file():
        
        return FileResponse(str(full_path))
    
    logger.error(f"File not found: {full_path} (decoded from: {file_path})")
    raise HTTPException(status_code=404, detail=f"File not found: {decoded_path}")

# Mount assets directory
assets_path = Path(settings.ASSETS_DIR)
assets_path.mkdir(parents=True, exist_ok=True)
app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(woods.router, prefix="/api/woods", tags=["woods"])
app.include_router(designs.router, prefix="/api/designs", tags=["designs"])
app.include_router(models.router, prefix="/api/models", tags=["models"])
app.include_router(export.router, prefix="/api/export", tags=["export"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])

@app.get("/")
async def root():
    return {"message": "Door Designer API"}

@app.get("/api/health")
async def health():
    return {"status": "healthy"}


