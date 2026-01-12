from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Project
from app.security import get_current_active_user
from pathlib import Path
import json
import shutil

router = APIRouter()

@router.post("/{project_id}")
async def export_gltf(
    project_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Load the base glTF model
    # Path from /app/app/routers/export.py to /app/Design/3D model/door_gltF/door.gltf
    base_model_path = Path(__file__).parent.parent.parent / "Design" / "3D model" / "door_gltF" / "door.gltf"
    
    if not base_model_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Base door model not found at {base_model_path}"
        )
    
    # Read and modify the glTF file
    with open(base_model_path, 'r') as f:
        gltf_data = json.load(f)
    
    # Update materials with project settings
    # This is a simplified version - in production, you'd want to properly modify
    # the glTF structure based on project dimensions and textures
    
    # Save modified glTF
    export_dir = Path(__file__).parent.parent.parent / "assets" / "exports"
    export_dir.mkdir(parents=True, exist_ok=True)
    
    export_path = export_dir / f"project_{project_id}_door.gltf"
    
    with open(export_path, 'w') as f:
        json.dump(gltf_data, f, indent=2)
    
    # Copy associated .bin file if it exists
    bin_path = base_model_path.parent / "door.bin"
    if bin_path.exists():
        shutil.copy(bin_path, export_dir / f"project_{project_id}_door.bin")
    
    # Update project with export URL
    project.exported_gltf_url = f"/assets/exports/project_{project_id}_door.gltf"
    db.commit()
    
    return FileResponse(
        export_path,
        media_type="model/gltf+json",
        filename=f"door_{project_id}.gltf"
    )

@router.post("/import")
async def import_gltf(
    file_path: str,
    project_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Import functionality - would need file upload handling
    # For now, this is a placeholder
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Import functionality coming soon"
    )



