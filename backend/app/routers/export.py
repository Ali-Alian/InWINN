from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Project
from app.security import get_current_active_user
from pathlib import Path
from fpdf import FPDF
import json
import shutil

router = APIRouter()

@router.post("/{project_id}")
async def export_gltf(project_id: int, current_user = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    
    base_model_path = Path(__file__).parent.parent.parent / "Design" / "3D model" / "door_gltF" / "door.gltf"
    if not base_model_path.exists(): raise HTTPException(status_code=404, detail=f"Base model not found at {base_model_path}")
    
    with open(base_model_path, 'r') as f:
        gltf_data = json.load(f)
    
    export_dir = Path(__file__).parent.parent.parent / "assets" / "exports"
    export_dir.mkdir(parents=True, exist_ok=True)
    export_path = export_dir / f"project_{project_id}_door.gltf"
    
    with open(export_path, 'w') as f:
        json.dump(gltf_data, f, indent=2)
    
    bin_path = base_model_path.parent / "door.bin"
    if bin_path.exists():
        shutil.copy(bin_path, export_dir / f"project_{project_id}_door.bin")
    
    project.exported_gltf_url = f"/assets/exports/project_{project_id}_door.gltf"
    db.commit()
    return FileResponse(export_path, media_type="model/gltf+json", filename=f"door_{project_id}.gltf")

# PDF EXPORT FOR ADMINS AND USERS
@router.get("/{project_id}/pdf")
def export_project_pdf(project_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    # Security: Ensure the user is either the admin or the owner of the project
    if not current_user.is_admin and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this PDF")
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, txt=f"Factory Work Order: #{project.id}", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, txt=f"Project Name: {project.name}", ln=True)
    pdf.cell(0, 10, txt=f"Client Name: {project.client_full_name or 'N/A'}", ln=True)
    pdf.cell(0, 10, txt=f"Company: {project.company_name or 'N/A'}", ln=True)
    pdf.cell(0, 10, txt=f"Contact Phone: {project.client_phone or 'N/A'}", ln=True)
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, txt="Order Specifications", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, txt=f"Dimensions: {project.door_width}m W x {project.door_height}m H x {project.door_thickness}m T", ln=True)
    pdf.cell(0, 10, txt=f"Total Quantity: {project.quantity} doors", ln=True)
    
    # New Design and Color details
    door_design_name = project.door_design.name if project.door_design else "Standard"
    door_color = project.door_color_url or "N/A"
    frame_color = project.frame_color_url or "N/A"
    
    pdf.cell(0, 10, txt=f"Door Design: {door_design_name}", ln=True)
    pdf.cell(0, 10, txt=f"Door Color: {door_color}", ln=True)
    pdf.cell(0, 10, txt=f"Frame Color: {frame_color}", ln=True)
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, txt="Logistics", ln=True)
    pdf.set_font("Arial", size=12)
    delivery_method = project.delivery_method.upper() if project.delivery_method else 'N/A'
    pdf.cell(0, 10, txt=f"Method: {delivery_method}", ln=True)
    pdf.cell(0, 10, txt=f"Address: {project.delivery_address or 'N/A'}", ln=True)
    
    pdf_bytes = pdf.output(dest='S').encode('latin-1')
    return Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=work_order_{project.id}.pdf"})