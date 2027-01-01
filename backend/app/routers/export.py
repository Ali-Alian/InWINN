from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response
from fpdf import FPDF
from sqlalchemy.orm import Session

from app.database import get_db
from app.language import language_of, say
from app.models import Project, color_name, name_in
from app.security import get_current_active_user

router = APIRouter()
FONTS = Path(__file__).parent.parent / "fonts"


def centimeters(meters):
    return f"{round(meters * 100, 1):g}" if meters else "?"


def work_order(project: Project, language: str) -> bytes:
    def t(sentence, **values):
        return say(sentence, language, **values)

    right_to_left = language != "en"
    side = "R" if right_to_left else "L"
    pdf = FPDF()
    pdf.add_page()
    pdf.add_font("Vazirmatn", "", FONTS / "Vazirmatn-Regular.ttf")
    pdf.add_font("Vazirmatn", "B", FONTS / "Vazirmatn-Bold.ttf")
    pdf.set_text_shaping(True)  # joins Arabic and Persian letters and writes them from right to left
    label_width = 45
    label_x, value_x = pdf.l_margin, pdf.l_margin + label_width
    if right_to_left:
        label_x, value_x = pdf.l_margin + pdf.epw - label_width, pdf.l_margin

    def section(title, rows):
        pdf.ln(4)
        pdf.set_font("Vazirmatn", "B", 12)
        pdf.cell(0, 9, t(title), new_x="LMARGIN", new_y="NEXT", border="B", align=side)
        pdf.ln(2)
        for label, value in rows:
            pdf.set_font("Vazirmatn", "", 11)
            if pdf.will_page_break(7):
                pdf.add_page()
            pdf.set_x(label_x)
            pdf.cell(label_width, 7, t(label), align=side)
            pdf.set_x(value_x)
            pdf.multi_cell(pdf.epw - label_width, 7, str(value or t("N/A")), align=side, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Vazirmatn", "B", 16)
    pdf.cell(0, 10, t("Factory Work Order: #{number}", number=project.id), align="C", new_x="LMARGIN", new_y="NEXT")

    status = t(project.status.capitalize())
    if project.approved_at:
        status = t("Approved on {date}", date=f"{project.approved_at:%Y-%m-%d}")
    section("Request", [
        ("Name", project.name),
        ("Status", status),
        ("Company", project.company_name),
        ("Contact", project.client_full_name),
        ("Phone", project.client_phone),
    ])
    section("Door", [
        ("Quantity", t("1 door" if project.quantity == 1 else "{number} doors", number=project.quantity)),
        ("Design", project.door_design and name_in(project.door_design, language)),
        ("Door color", color_name(project.door_color, project.door_color_url, language)),
        ("Frame color", color_name(project.frame_color, project.frame_color_url, language)),
        *((label, t("{number} cm", number=centimeters(size))) for label, size in [
            ("Width", project.door_width), ("Height", project.door_height),
            ("Thickness", project.door_thickness), ("Frame depth", project.frame_thickness),
        ]),
    ])
    delivery = project.delivery_method == "delivery"
    section("Delivery", [
        ("Method", t("Delivery" if delivery else "Self pickup")),
        *([("Address", project.delivery_address)] if delivery else []),
    ])
    return bytes(pdf.output())


@router.get("/{project_id}/pdf")
def export_project_pdf(project_id: int, request: Request, db: Session = Depends(get_db), current_user=Depends(get_current_active_user)):
    """For InWinn, and for the customer who sent the request."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Request not found")
    if not current_user.is_admin and (project.user_id != current_user.id or project.hidden_by_customer):
        raise HTTPException(status_code=403, detail="Not authorized to view this PDF")
    return Response(
        content=work_order(project, language_of(request)),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=work_order_{project.id}.pdf"},
    )
