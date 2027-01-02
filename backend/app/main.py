from fastapi import FastAPI
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.language import language_of, say
from app.routers import auth, projects, woods, designs, admin, models as models_router, export
import mimetypes
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
def explain_wrong_values(request, error):
    """One readable sentence, as in all other error answers, so that the website can show it."""
    language = language_of(request)
    if language != "en":  # the sentences below exist only in English
        return JSONResponse(status_code=422, content={"detail": say("Please check what you have entered.", language)})
    sentences = []
    for item in error.errors():
        field = [str(part).replace("_", " ") for part in item["loc"] if part != "body"][-1:]
        sentences.append(": ".join([*field, item["msg"].removeprefix("Value error, ")]))
    return JSONResponse(status_code=422, content={"detail": ". ".join(sentences)})


@app.exception_handler(HTTPException)
async def explain_in_the_right_language(request, error):
    error.detail = say(error.detail, language_of(request))
    return await http_exception_handler(request, error)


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

# Python 3.11 does not know these two and would send them as plain text
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("model/gltf-binary", ".glb")


class DesignFiles(StaticFiles):
    """Lets browsers keep design files instead of downloading them on every visit."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.status_code in (200, 304):
            if path.replace(os.sep, "/").startswith("web/"):
                # File names contain a content hash, so a changed file gets a new address
                response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
            else:
                response.headers["Cache-Control"] = "no-cache"  # reuse after checking for changes
        return response


if os.path.exists(design_path):
    app.mount("/design", DesignFiles(directory=design_path), name="design")
else:
    print(f"WARNING: Design folder not found at {design_path}")

@app.get("/")
def read_root():
    return {"message": "Door Designer API is running"}