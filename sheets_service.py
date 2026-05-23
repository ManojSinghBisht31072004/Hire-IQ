"""
sheets_service.py
Reads candidate data from Google Sheets (linked to Google Form responses).
"""

import os
from dotenv import load_dotenv
from googleapiclient.discovery import build
from drive_service import get_credentials

load_dotenv()

GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")


def get_sheets_service():
    return build("sheets", "v4", credentials=get_credentials())


def extract_file_id(drive_url: str) -> str:
    if not drive_url:
        return ""
    if "open?id=" in drive_url:
        return drive_url.split("open?id=")[-1].strip()
    if "/d/" in drive_url:
        return drive_url.split("/d/")[1].split("/")[0].strip()
    return drive_url.strip()


def get_candidates_from_sheet() -> list:
    service = get_sheets_service()
    sheet   = service.spreadsheets()

    result = sheet.values().get(
        spreadsheetId=GOOGLE_SHEET_ID,
        range="A2:H1000",
    ).execute()

    rows = result.get("values", [])
    candidates = []

    for row in rows:
        while len(row) < 8:
            row.append("")

        # ── Skip empty / deleted rows ──────────────────────────────────────
        name  = row[2].strip()
        email = row[3].strip() or row[1].strip()   # form email or login email

        if not name and not email:
            continue          # row was cleared in Sheets → ignore it

        candidate = {
            "timestamp":      row[0],
            "login_email":    row[1].strip(),   # B: Google-login email
            "name":           name,             # C: Full Name
            "email":          email,            # D: Email Address (form field)
            "phone":          row[4].strip(),   # E: Phone Number
            "linkedin":       row[5].strip(),   # F: LinkedIn Profile URL
            "experience":     row[6].strip(),   # G: Years of Experience
            "resume_link":    row[7].strip(),   # H: Resume Drive link
            "resume_file_id": extract_file_id(row[7]),
            "resume_text":    "",
            "score":          0,
            "summary":        "",
            "shortlisted":    False,
        }
        candidates.append(candidate)

    return candidates


def get_candidate_count() -> int:
    """Return total number of valid (non-empty) form submissions."""
    return len(get_candidates_from_sheet())
