# """
# drive_service.py
# Handles Google Drive operations:
#   - Upload resume file to Drive folder
#   - Read resume content from Drive
#   - Get shareable link for a file
# """

# import os
# import io
# from dotenv import load_dotenv
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request
# from googleapiclient.discovery import build
# from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

# from pdfminer.high_level import extract_text

# text = extract_text("resume.pdf")          # from a file path
# # or
# text = extract_text(buf)                   # from a BytesIO buffer

# load_dotenv()

# DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID")

# SCOPES = [
#     "https://www.googleapis.com/auth/drive",
#     "https://www.googleapis.com/auth/spreadsheets.readonly",
#     "https://www.googleapis.com/auth/calendar",
#     "https://www.googleapis.com/auth/gmail.send",
# ]


# def get_credentials():
#     creds = None
#     if os.path.exists("token.json"):
#         creds = Credentials.from_authorized_user_file("token.json", SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
#             creds = flow.run_local_server(port=0)
#         with open("token.json", "w") as token:
#             token.write(creds.to_json())
#     return creds


# def get_drive_service():
#     return build("drive", "v3", credentials=get_credentials())


# def upload_resume_to_drive(file_path: str, candidate_name: str) -> dict:
#     """Upload a resume file to Google Drive and return file id + link."""
#     service = get_drive_service()
#     file_name = f"{candidate_name}_Resume{os.path.splitext(file_path)[1]}"

#     file_metadata = {
#         "name": file_name,
#         "parents": [DRIVE_FOLDER_ID],
#     }

#     mime_type = "application/pdf"
#     if file_path.endswith(".docx"):
#         mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
#     elif file_path.endswith(".doc"):
#         mime_type = "application/msword"

#     media = MediaFileUpload(file_path, mimetype=mime_type)
#     file = service.files().create(
#         body=file_metadata,
#         media_body=media,
#         fields="id, webViewLink",
#     ).execute()

#     # Make it readable by anyone with link
#     service.permissions().create(
#         fileId=file["id"],
#         body={"type": "anyone", "role": "reader"},
#     ).execute()

#     return {
#         "file_id":   file["id"],
#         "drive_link": file["webViewLink"],
#         "file_name": file_name,
#     }


# def read_resume_content_from_drive(file_id: str) -> str:
#     """Download and return text content of a resume from Drive."""
#     service = get_drive_service()

#     # Try to export as plain text (works for Google Docs)
#     try:
#         request = service.files().export_media(fileId=file_id, mimeType="text/plain")
#         fh = io.BytesIO()
#         downloader = MediaIoBaseDownload(fh, request)
#         done = False
#         while not done:
#             _, done = downloader.next_chunk()
#         return fh.getvalue().decode("utf-8", errors="ignore")
#     except Exception:
#         pass

#     # Fallback: download raw bytes (PDF) — return placeholder for Gemini to handle
#     try:
#         request = service.files().get_media(fileId=file_id)
#         fh = io.BytesIO()
#         downloader = MediaIoBaseDownload(fh, request)
#         done = False
#         while not done:
#             _, done = downloader.next_chunk()
#         # Return raw bytes as string hint — Gemini will receive the file separately
#         return f"[PDF_BYTES:{len(fh.getvalue())} bytes — file_id:{file_id}]"
#     except Exception as e:
#         return f"Could not read resume: {e}"


# def get_files_in_folder() -> list:
#     """List all files in the hiring resumes Drive folder."""
#     service = get_drive_service()
#     results = service.files().list(
#         q=f"'{DRIVE_FOLDER_ID}' in parents and trashed=false",
#         fields="files(id, name, webViewLink, createdTime)",
#     ).execute()
#     return results.get("files", [])


# def copy_file_to_hiring_folder(file_id: str, candidate_name: str) -> dict:
#     """
#     Copy a file from Google Forms folder into our Hiring Resumes folder.
#     Returns new file id + shareable link.
#     """
#     service = get_drive_service()

#     # Get original file info
#     original = service.files().get(
#         fileId=file_id,
#         fields="name, mimeType"
#     ).execute()

#     ext = ""
#     if "pdf" in original.get("mimeType",""):
#         ext = ".pdf"
#     elif "word" in original.get("mimeType",""):
#         ext = ".docx"

#     new_name = f"{candidate_name}_Resume{ext}"

#     # Copy into our folder
#     copied = service.files().copy(
#         fileId=file_id,
#         body={
#             "name":    new_name,
#             "parents": [DRIVE_FOLDER_ID],
#         }
#     ).execute()

#     # Make it public readable
#     service.permissions().create(
#         fileId=copied["id"],
#         body={"type": "anyone", "role": "reader"},
#     ).execute()

#     # Get view link
#     file_info = service.files().get(
#         fileId=copied["id"],
#         fields="webViewLink"
#     ).execute()

#     return {
#         "file_id":    copied["id"],
#         "drive_link": file_info["webViewLink"],
#         "file_name":  new_name,
#     }
    
# # ══════════════════════════════════════════════════════════════════════════════
# # ADD THIS FUNCTION TO drive_service.py  (FIX #2 — resume content reading)
# # ══════════════════════════════════════════════════════════════════════════════
# #
# # Supports:
# #   • application/pdf          → text extracted via pdfminer.six
# #   • application/vnd.openxmlformats-officedocument.wordprocessingml.document
# #                              → text extracted via python-docx
# #   • text/plain               → read directly
# #   • Google Docs (native)     → exported as plain text via Drive export API
# #
# # Install once:
# #   pip install pdfminer.six python-docx --break-system-packages
# # ══════════════════════════════════════════════════════════════════════════════
 
# import io
 
 
# def read_resume_content_from_drive(file_id: str) -> str:
#     """
#     Download a resume from Google Drive by file_id and return its text.
 
#     Parameters
#     ----------
#     file_id : str
#         The Google Drive file ID stored on the candidate dict as
#         ``candidate["resume_file_id"]``.
 
#     Returns
#     -------
#     str
#         Extracted plain text, or an error message prefixed with "[Error]".
#     """
 
#     service = get_drive_service()          # reuse the existing helper
 
#     # ── Step 1: get the file metadata to know the MIME type ───────────────
#     meta = (
#         service.files()
#         .get(fileId=file_id, fields="name,mimeType")
#         .execute()
#     )
#     mime = meta.get("mimeType", "")
#     name = meta.get("name", file_id)
 
#     # ── Step 2: download raw bytes (or export for Google Docs) ────────────
#     try:
#         if mime == "application/vnd.google-apps.document":
#             # Google Doc → export as plain text
#             raw = (
#                 service.files()
#                 .export(fileId=file_id, mimeType="text/plain")
#                 .execute()
#             )
#             return raw.decode("utf-8", errors="replace")
 
#         else:
#             # Binary file → download as-is
#             raw = (
#                 service.files()
#                 .get_media(fileId=file_id)
#                 .execute()
#             )
 
#     except Exception as e:
#         return f"[Error] Could not download '{name}' from Drive: {e}"
 
#     buf = io.BytesIO(raw)
 
#     # ── Step 3: extract text based on MIME type ───────────────────────────
#     if mime == "application/pdf":
#         try:
#             from pdfminer.high_level import extract_text as pdf_extract_text
#             return pdf_extract_text(buf) or "[Empty PDF — no extractable text]"
#         except ImportError:
#             return (
#                 "[Error] pdfminer.six not installed. "
#                 "Run: pip install pdfminer.six --break-system-packages"
#             )
#         except Exception as e:
#             return f"[Error] PDF parse failed for '{name}': {e}"
 
#     elif mime in (
#         "application/vnd.openxmlformats-officedocument"
#         ".wordprocessingml.document",
#         "application/msword",
#     ):
#         try:
#             import docx as _docx
#             doc = _docx.Document(buf)
#             return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
#         except ImportError:
#             return (
#                 "[Error] python-docx not installed. "
#                 "Run: pip install python-docx --break-system-packages"
#             )
#         except Exception as e:
#             return f"[Error] DOCX parse failed for '{name}': {e}"
 
#     elif mime.startswith("text/"):
#         return raw.decode("utf-8", errors="replace")
 
#     else:
#         return (
#             f"[Unsupported MIME type: {mime}] "
#             "Only PDF, DOCX, and plain-text resumes can be read."
#         )



"""
drive_service.py

Handles Google Drive operations:
    • Upload resume file to Drive folder
    • Read resume content from Drive
    • Get shareable link for a file
"""

import os
import io
import tempfile

from dotenv import load_dotenv

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

from googleapiclient.discovery import build
from googleapiclient.http import (
    MediaIoBaseDownload,
    MediaFileUpload,
)

from pdfminer.high_level import extract_text

load_dotenv()

# ── Environment ─────────────────────────────────────────────────────────────
DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID")

# ── Google API Scopes ───────────────────────────────────────────────────────
SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/gmail.send",
]


# ═════════════════════════════════════════════════════════════════════════════
# AUTH
# ═════════════════════════════════════════════════════════════════════════════
def get_credentials():

    creds = None

    if os.path.exists("token.json"):

        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:

            creds.refresh(Request())

        else:

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:

            token.write(creds.to_json())

    return creds


def get_drive_service():

    return build(
        "drive",
        "v3",
        credentials=get_credentials()
    )


# ═════════════════════════════════════════════════════════════════════════════
# UPLOAD RESUME
# ═════════════════════════════════════════════════════════════════════════════
def upload_resume_to_drive(
    file_path: str,
    candidate_name: str
) -> dict:
    """
    Upload a resume file to Google Drive.
    """

    service = get_drive_service()

    file_name = (
        f"{candidate_name}_Resume"
        f"{os.path.splitext(file_path)[1]}"
    )

    file_metadata = {
        "name": file_name,
        "parents": [DRIVE_FOLDER_ID],
    }

    mime_type = "application/pdf"

    if file_path.endswith(".docx"):

        mime_type = (
            "application/vnd.openxmlformats-officedocument"
            ".wordprocessingml.document"
        )

    elif file_path.endswith(".doc"):

        mime_type = "application/msword"

    media = MediaFileUpload(
        file_path,
        mimetype=mime_type,
        resumable=True
    )

    uploaded = (
        service.files()
        .create(
            body=file_metadata,
            media_body=media,
            fields="id"
        )
        .execute()
    )

    file_id = uploaded.get("id")

    # ── Make Public ─────────────────────────────────────
    service.permissions().create(
        fileId=file_id,
        body={
            "type": "anyone",
            "role": "reader",
        },
    ).execute()

    drive_link = (
        f"https://drive.google.com/file/d/"
        f"{file_id}/view"
    )

    return {
        "file_id": file_id,
        "drive_link": drive_link,
        "file_name": file_name,
    }


# ═════════════════════════════════════════════════════════════════════════════
# READ RESUME CONTENT
# ═════════════════════════════════════════════════════════════════════════════
def read_resume_content_from_drive(
    file_id: str
) -> str:
    """
    Download a resume from Google Drive
    and extract plain text.

    Supports:
        • PDF
        • DOCX
        • TXT
        • Google Docs
    """

    service = get_drive_service()

    # ── Step 1: Metadata ───────────────────────────────
    meta = (
        service.files()
        .get(
            fileId=file_id,
            fields="name,mimeType"
        )
        .execute()
    )

    mime = meta.get("mimeType", "")
    name = meta.get("name", file_id)

    # ── Step 2: Download Bytes ─────────────────────────
    try:

        if mime == "application/vnd.google-apps.document":

            raw = (
                service.files()
                .export(
                    fileId=file_id,
                    mimeType="text/plain"
                )
                .execute()
            )

            return raw.decode(
                "utf-8",
                errors="replace"
            )

        else:

            request = service.files().get_media(
                fileId=file_id
            )

            fh = io.BytesIO()

            downloader = MediaIoBaseDownload(
                fh,
                request
            )

            done = False

            while not done:

                _, done = downloader.next_chunk()

            raw = fh.getvalue()

    except Exception as e:

        return (
            f"[Error] Could not download "
            f"'{name}' from Drive: {e}"
        )

    # ── Step 3: Extract Text ───────────────────────────
    if mime == "application/pdf":

        try:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as tmp:

                tmp.write(raw)
                tmp_path = tmp.name

            text = extract_text(tmp_path)

            os.unlink(tmp_path)

            return (
                text
                or "[Empty PDF — no extractable text]"
            )

        except Exception as e:

            return (
                f"[Error] PDF parse failed "
                f"for '{name}': {e}"
            )

    elif mime in (
        "application/vnd.openxmlformats-officedocument"
        ".wordprocessingml.document",

        "application/msword",
    ):

        try:

            import docx

            buf = io.BytesIO(raw)

            doc = docx.Document(buf)

            return "\n".join(
                p.text
                for p in doc.paragraphs
                if p.text.strip()
            )

        except ImportError:

            return (
                "[Error] python-docx not installed.\n"
                "Run: pip install python-docx"
            )

        except Exception as e:

            return (
                f"[Error] DOCX parse failed "
                f"for '{name}': {e}"
            )

    elif mime.startswith("text/"):

        return raw.decode(
            "utf-8",
            errors="replace"
        )

    else:

        return (
            f"[Unsupported MIME type: {mime}] "
            "Only PDF, DOCX, and text resumes supported."
        )


# ═════════════════════════════════════════════════════════════════════════════
# LIST FILES
# ═════════════════════════════════════════════════════════════════════════════
def get_files_in_folder() -> list:

    service = get_drive_service()

    results = (
        service.files()
        .list(
            q=(
                f"'{DRIVE_FOLDER_ID}' in parents "
                f"and trashed=false"
            ),

            fields=(
                "files("
                "id,"
                "name,"
                "webViewLink,"
                "createdTime"
                ")"
            ),
        )
        .execute()
    )

    return results.get("files", [])


# ═════════════════════════════════════════════════════════════════════════════
# COPY FILE
# ═════════════════════════════════════════════════════════════════════════════
def copy_file_to_hiring_folder(
    file_id: str,
    candidate_name: str
) -> dict:
    """
    Copy Google Form uploaded resume
    into Hiring Resume folder.
    """

    service = get_drive_service()

    original = (
        service.files()
        .get(
            fileId=file_id,
            fields="name,mimeType"
        )
        .execute()
    )

    ext = ""

    if "pdf" in original.get("mimeType", ""):

        ext = ".pdf"

    elif "word" in original.get("mimeType", ""):

        ext = ".docx"

    new_name = f"{candidate_name}_Resume{ext}"

    copied = (
        service.files()
        .copy(
            fileId=file_id,
            body={
                "name": new_name,
                "parents": [DRIVE_FOLDER_ID],
            }
        )
        .execute()
    )

    # ── Make Public ─────────────────────────────────────
    service.permissions().create(
        fileId=copied["id"],
        body={
            "type": "anyone",
            "role": "reader",
        },
    ).execute()

    drive_link = (
        f"https://drive.google.com/file/d/"
        f"{copied['id']}/view"
    )

    return {
        "file_id": copied["id"],
        "drive_link": drive_link,
        "file_name": new_name,
    }


# ═════════════════════════════════════════════════════════════════════════════
# SHAREABLE LINK
# ═════════════════════════════════════════════════════════════════════════════
def get_drive_link(file_id: str) -> str:

    return (
        f"https://drive.google.com/file/d/"
        f"{file_id}/view"
    )