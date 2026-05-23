# """
# pdf_service.py
# Generates a professional offer letter PDF using fpdf2.
# Uses DejaVu Unicode font to support all characters including em dash —
# """

# import os
# from datetime import datetime
# from fpdf import FPDF
# from dotenv import load_dotenv

# load_dotenv()

# COMPANY_NAME = os.getenv("COMPANY_NAME", "Our Company")
# HR_EMAIL     = os.getenv("HR_EMAIL", "hr@company.com")

# # ── DejaVu font path (bundled with fpdf2) ─────────────────────────────────────
# import fpdf
# FPDF2_DIR  = os.path.dirname(fpdf.__file__)
# FONT_DIR   = os.path.join(FPDF2_DIR, "fonts")
# FONT_R     = os.path.join(FONT_DIR, "DejaVuSans.ttf")
# FONT_B     = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
# FONT_I     = os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")


# class OfferLetterPDF(FPDF):

#     def _load_fonts(self):
#         self.add_font("DejaVu",  "",  FONT_R, uni=True)
#         self.add_font("DejaVu",  "B", FONT_B, uni=True)
#         self.add_font("DejaVu",  "I", FONT_I, uni=True)

#     def header(self):
#         self.set_font("DejaVu", "B", 18)
#         self.set_text_color(79, 142, 247)
#         self.cell(0, 12, COMPANY_NAME, align="C", new_x="LMARGIN", new_y="NEXT")
#         self.set_font("DejaVu", "", 10)
#         self.set_text_color(120, 120, 120)
#         self.cell(0, 6, "Official Offer Letter", align="C", new_x="LMARGIN", new_y="NEXT")
#         self.ln(4)
#         self.set_draw_color(79, 142, 247)
#         self.set_line_width(0.8)
#         self.line(10, self.get_y(), 200, self.get_y())
#         self.ln(6)

#     def footer(self):
#         self.set_y(-15)
#         self.set_font("DejaVu", "I", 8)
#         self.set_text_color(150, 150, 150)
#         self.cell(0, 10, f"{COMPANY_NAME} · {HR_EMAIL} · Confidential", align="C")


# def generate_offer_letter_pdf(
#     candidate_name: str,
#     role_title: str,
#     offer_text: str,
#     output_path: str = None,
# ) -> str:
#     """
#     Generate offer letter PDF and save to output_path.
#     Returns the file path.
#     """
#     if not output_path:
#         safe_name   = candidate_name.replace(" ", "_")
#         output_path = f"offer_letter_{safe_name}.pdf"

#     pdf = OfferLetterPDF()
#     pdf._load_fonts()                          # load Unicode fonts first
#     pdf.add_page()
#     pdf.set_margins(20, 20, 20)
#     pdf.set_auto_page_break(auto=True, margin=20)

#     # ── Date ──────────────────────────────────────────────────────────────
#     pdf.set_font("DejaVu", "", 10)
#     pdf.set_text_color(100, 100, 100)
#     pdf.cell(
#         0, 8,
#         f"Date: {datetime.now().strftime('%d %B %Y')}",
#         new_x="LMARGIN", new_y="NEXT",
#     )
#     pdf.ln(4)

#     # ── Greeting ──────────────────────────────────────────────────────────
#     pdf.set_font("DejaVu", "B", 13)
#     pdf.set_text_color(30, 30, 30)
#     pdf.cell(
#         0, 10,
#         f"Dear {candidate_name},",
#         new_x="LMARGIN", new_y="NEXT",
#     )
#     pdf.ln(2)

#     # ── Subject line ──────────────────────────────────────────────────────
#     pdf.set_font("DejaVu", "B", 11)
#     pdf.set_text_color(79, 142, 247)
#     pdf.cell(
#         0, 8,
#         f"Subject: Offer of Employment - {role_title}",   # plain hyphen, safe
#         new_x="LMARGIN", new_y="NEXT",
#     )
#     pdf.ln(4)

#     # ── Body ──────────────────────────────────────────────────────────────
#     pdf.set_font("DejaVu", "", 11)
#     pdf.set_text_color(50, 50, 50)
#     pdf.multi_cell(0, 7, offer_text)
#     pdf.ln(6)

#     # ── Signature block ───────────────────────────────────────────────────
#     pdf.set_draw_color(220, 220, 220)
#     pdf.set_line_width(0.4)
#     pdf.line(20, pdf.get_y(), 190, pdf.get_y())
#     pdf.ln(6)

#     pdf.set_font("DejaVu", "B", 11)
#     pdf.set_text_color(30, 30, 30)
#     pdf.cell(0, 8, "Authorized Signatory", new_x="LMARGIN", new_y="NEXT")

#     pdf.set_font("DejaVu", "", 10)
#     pdf.set_text_color(100, 100, 100)
#     pdf.cell(0, 6, COMPANY_NAME, new_x="LMARGIN", new_y="NEXT")
#     pdf.cell(0, 6, HR_EMAIL,     new_x="LMARGIN", new_y="NEXT")

#     pdf.output(output_path)
#     return output_path

"""
pdf_service.py
Generates offer letter PDF using reportlab.
No external fonts needed — full Unicode support built in.
"""

import os
from datetime import datetime
from dotenv import load_dotenv

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT

load_dotenv()

COMPANY_NAME = os.getenv("COMPANY_NAME", "Our Company")
HR_EMAIL     = os.getenv("HR_EMAIL", "hr@company.com")


def generate_offer_letter_pdf(
    candidate_name: str,
    role_title: str,
    offer_text: str,
    output_path: str = None,
) -> str:

    if not output_path:
        safe_name   = candidate_name.replace(" ", "_")
        output_path = f"offer_letter_{safe_name}.pdf"

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=20*mm,
        bottomMargin=20*mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "title",
        parent=styles["Normal"],
        fontSize=20,
        textColor=colors.HexColor("#4f8ef7"),
        alignment=TA_CENTER,
        spaceAfter=4,
        fontName="Helvetica-Bold",
    )

    sub_style = ParagraphStyle(
        "sub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#888888"),
        alignment=TA_CENTER,
        spaceAfter=8,
    )

    date_style = ParagraphStyle(
        "date",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#888888"),
        alignment=TA_LEFT,
        spaceAfter=8,
    )

    greeting_style = ParagraphStyle(
        "greeting",
        parent=styles["Normal"],
        fontSize=13,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1e1e1e"),
        spaceAfter=6,
    )

    subject_style = ParagraphStyle(
        "subject",
        parent=styles["Normal"],
        fontSize=11,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#4f8ef7"),
        spaceAfter=10,
    )

    body_style = ParagraphStyle(
        "body",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#323232"),
        leading=18,
        spaceAfter=6,
    )

    sign_style = ParagraphStyle(
        "sign",
        parent=styles["Normal"],
        fontSize=11,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1e1e1e"),
        spaceAfter=4,
    )

    footer_style = ParagraphStyle(
        "footer",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#888888"),
        spaceAfter=2,
    )

    story = []

    # Header
    story.append(Paragraph(COMPANY_NAME, title_style))
    # story.append(Paragraph("Official Offer Letter", sub_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#4f8ef7")))
    story.append(Spacer(1, 10*mm))

    # Date
    story.append(Paragraph(
        f"Date: {datetime.now().strftime('%d %B %Y')}",
        date_style,
    ))

    # Greeting
    story.append(Paragraph(f"Dear {candidate_name},", greeting_style))

    # Subject
    story.append(Paragraph(
        f"Subject: Offer of Employment - {role_title}",
        subject_style,
    ))

    # Body
    for line in offer_text.split("\n"):
        line = line.strip()
        if line:
            story.append(Paragraph(line, body_style))
        else:
            story.append(Spacer(1, 4*mm))

    story.append(Spacer(1, 8*mm))

    # Signature
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dddddd")))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("Authorized Signatory", sign_style))
    story.append(Paragraph(COMPANY_NAME, footer_style))
    story.append(Paragraph(HR_EMAIL, footer_style))

    doc.build(story)
    return output_path