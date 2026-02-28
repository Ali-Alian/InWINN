from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app.routers import auth, projects, woods, designs, admin, models as models_router, export
import os

# Create Database Tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- CORS CONFIGURATION (CRITICAL FOR LIVE DEPLOYMENT) ---
origins = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://distinguished-possibility-production.up.railway.app",  # Old URL
    "https://inwinn.up.railway.app",  # NEW URL - ADD THIS
    "https://inwinn-production-6945.up.railway.app",  # Backend URL
    "*",  # Allow all (temporary for testing)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,    # Allow these origins
    allow_credentials=True,
    allow_methods=["*"],      # Allow all methods (GET, POST, etc.)
    allow_headers=["*"],      # Allow all headers
)

# --- ROUTERS ---
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(woods.router, prefix="/api/woods", tags=["woods"])
app.include_router(designs.router, prefix="/api/designs", tags=["designs"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(models_router.router, prefix="/api/models", tags=["models"])
app.include_router(export.router, prefix="/api/export", tags=["export"])

# --- STATIC FILES (IMAGES/TEXTURES) ---
# This serves files from backend/design folder
# We use os.path to make sure it finds the folder correctly on Linux servers
design_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "design")

if os.path.exists(design_path):
    app.mount("/design", StaticFiles(directory=design_path), name="design")
else:
    print(f"WARNING: Design folder not found at {design_path}")

@app.get("/")
def read_root():
    return {"message": "Door Designer API is running"}