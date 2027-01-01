from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from fpdf import FPDF
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project
from app.security import get_current_active_user

router = APIRouter()
FONTS = Path(__file__).parent.parent / "fonts"


def centimeters(meters):
    return f"{round(meters * 100, 1):g}" if meters else "?"


def work_order(project: Project) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.add_font("Vazirmatn", "", FONTS / "Vazirmatn-Regular.ttf")
    pdf.add_font("Vazirmatn", "B", FONTS / "Vazirmatn-Bold.ttf")
    pdf.set_text_shaping(True)  # joins Arabic and Persian letters and writes them from right to left

    def section(title, rows):
        pdf.ln(4)
        pdf.set_font("Vazirmatn", "B", 12)
        pdf.cell(0, 9, title, new_x="LMARGIN", new_y="NEXT", border="B")
        pdf.ln(2)
        for label, value in rows:
            pdf.set_font("Vazirmatn", "", 11)
            pdf.cell(45, 7, label)
            pdf.multi_cell(0, 7, str(value or "N/A"), align="L", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Vazirmatn", "B", 16)
    pdf.cell(0, 10, f"Factory Work Order: #{project.id}", align="C", new_x="LMARGIN", new_y="NEXT")

    status = project.status.capitalize()
    if project.approved_at:
        status += f" on {project.approved_at:%Y-%m-%d}"
    section("Request", [
        ("Name", project.name),
        ("Status", status),
        ("Company", project.company_name),
        ("Contact", project.client_full_name),
        ("Phone", project.client_phone),
    ])
    section("Door", [
        ("Quantity", f"{project.quantity} {'door' if project.quantity == 1 else 'doors'}"),
        ("Design", project.door_design_name),
        ("Door color", project.door_color_name),
        ("Frame color", project.frame_color_name),
        ("Width", f"{centimeters(project.door_width)} cm"),
        ("Height", f"{centimeters(project.door_height)} cm"),
        ("Thickness", f"{centimeters(project.door_thickness)} cm"),
        ("Frame depth", f"{centimeters(project.frame_thickness)} cm"),
    ])
    delivery = project.delivery_method == "delivery"
    section("Delivery", [
        ("Method", "Delivery" if delivery else "Self pickup"),
        *([("Address", project.delivery_address)] if delivery else []),
    ])
    return bytes(pdf.output())


@router.get("/{project_id}/pdf")
def export_project_pdf(project_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_active_user)):
    """For InWinn, and for the customer who sent the request."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Request not found")
    if not current_user.is_admin and (project.user_id != current_user.id or project.hidden_by_customer):
        raise HTTPException(status_code=403, detail="Not authorized to view this PDF")
    return Response(
        content=work_order(project),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=work_order_{project.id}.pdf"},
    )
