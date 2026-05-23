"""
email_service.py
Handles all Gmail SMTP email sending:
  - JD email to HR
  - Interview invite email to candidate
  - Offer letter email to candidate
  - Regret email to candidate
"""

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

load_dotenv()

SENDER_EMAIL       = os.getenv("SENDER_EMAIL")
SENDER_APP_PASSWORD = os.getenv("SENDER_APP_PASSWORD")
HR_EMAIL           = os.getenv("HR_EMAIL")
COMPANY_NAME       = os.getenv("COMPANY_NAME", "Our Company")


def _send(to: str, subject: str, body: str, attachment_path: str = None):
    msg = MIMEMultipart()
    msg["From"]    = SENDER_EMAIL
    msg["To"]      = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={os.path.basename(attachment_path)}",
        )
        msg.attach(part)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, to, msg.as_string())


# ── 1. Send JD to HR email ────────────────────────────────────────────────
def send_jd_email(role_title: str, job_description: str, portals: list):
    subject = f"[{COMPANY_NAME}] New Job Description — {role_title}"
    portals_html = "".join(f"<li>{p}</li>" for p in portals)
    body = f"""
    <html><body style="font-family:Arial,sans-serif;color:#333">
      <h2 style="color:#4f8ef7">Job Description Ready — {role_title}</h2>
      <p>The following JD has been approved and posted to:</p>
      <ul>{portals_html}</ul>
      <hr>
      <div style="background:#f9f9f9;padding:16px;border-radius:8px;white-space:pre-wrap">{job_description}</div>
      <br>
      <p style="color:#888;font-size:12px">Sent by Smart Hiring Assistant · {COMPANY_NAME}</p>
    </body></html>
    """
    _send(HR_EMAIL, subject, body)
    return True


# # ── 2. Send interview invite to candidate ────────────────────────────────
# def send_interview_invite(
#     candidate_name: str,
#     candidate_email: str,
#     role_title: str,
#     slot: str,
#     meet_link: str,
# ):
#     subject = f"Interview Invitation — {role_title} at {COMPANY_NAME}"
#     body = f"""
#     <html><body style="font-family:Arial,sans-serif;color:#333">
#       <h2 style="color:#4f8ef7">Interview Invitation</h2>
#       <p>Dear <strong>{candidate_name}</strong>,</p>
#       <p>We are pleased to invite you for an interview for the role of <strong>{role_title}</strong> at <strong>{COMPANY_NAME}</strong>.</p>
#       <table style="border-collapse:collapse;width:100%;max-width:500px">
#         <tr><td style="padding:8px;background:#f0f4ff;font-weight:bold">Date & Time</td>
#             <td style="padding:8px">{slot}</td></tr>
#         <tr><td style="padding:8px;background:#f0f4ff;font-weight:bold">Platform</td>
#             <td style="padding:8px">Google Meet</td></tr>
#         <tr><td style="padding:8px;background:#f0f4ff;font-weight:bold">Meeting Link</td>
#             <td style="padding:8px"><a href="{meet_link}">{meet_link}</a></td></tr>
#       </table>
#       <br>
#       <p><strong>Please prepare:</strong></p>
#       <ul>
#         <li>Your updated resume</li>
#         <li>Portfolio or past project links</li>
#         <li>Stable internet connection</li>
#       </ul>
#       <p>Best of luck!</p>
#       <p style="color:#888;font-size:12px">HR Team · {COMPANY_NAME}</p>
#     </body></html>
#     """
#     _send(candidate_email, subject, body)
#     return True

# ── 2. Send interview invite to candidate ────────────────────────────────
def send_interview_invite(
    candidate_name: str,
    candidate_email: str,
    role_title: str,
    slot: str,
    meet_link: str,
):
    subject = f"Interview Invitation — {role_title} at {COMPANY_NAME}"

    body = f"""
    <html>
    <body style="font-family:Arial,sans-serif;color:#333">

      <h2 style="color:#4f8ef7">
        Interview Invitation
      </h2>

      <p>
        Dear <strong>{candidate_name}</strong>,
      </p>

      <p>
        We are pleased to invite you for an interview
        for the role of <strong>{role_title}</strong>
        at <strong>{COMPANY_NAME}</strong>.
      </p>

      <table style="border-collapse:collapse;width:100%;max-width:500px">

        <tr>
          <td style="padding:8px;background:#f0f4ff;font-weight:bold">
            Date & Time
          </td>

          <td style="padding:8px">
            {slot}
          </td>
        </tr>

        <tr>
          <td style="padding:8px;background:#f0f4ff;font-weight:bold">
            Platform
          </td>

          <td style="padding:8px">
            Google Meet
          </td>
        </tr>

        <tr>
          <td style="padding:8px;background:#f0f4ff;font-weight:bold">
            Meeting Link
          </td>

          <td style="padding:8px">
            <a href="{meet_link}">
              {meet_link}
            </a>
          </td>
        </tr>

      </table>

      <br>

      <p><strong>Please prepare:</strong></p>

      <ul>
        <li>Your updated resume</li>
        <li>Portfolio or past project links</li>
        <li>Stable internet connection</li>
      </ul>

      <p>Best of luck!</p>

      <p style="color:#888;font-size:12px">
        HR Team · {COMPANY_NAME}
      </p>

    </body>
    </html>
    """

    # ── Debug Prints ─────────────────────────────────────
    print(f"Sending invite to: {candidate_email}")
    print(f"Meet link: {meet_link}")
    print(f"Slot: {slot}")

    _send(candidate_email, subject, body)

    return True



# ── 3. Send offer letter to candidate ────────────────────────────────────
def send_offer_letter(
    candidate_name: str,
    candidate_email: str,
    role_title: str,
    offer_text: str,
    pdf_path: str = None,
):
    subject = f"Offer Letter — {role_title} at {COMPANY_NAME}"
    body = f"""
    <html><body style="font-family:Arial,sans-serif;color:#333">
      <h2 style="color:#22c55e">Congratulations, {candidate_name}! 🎉</h2>
      <p>We are thrilled to offer you the position of <strong>{role_title}</strong> at <strong>{COMPANY_NAME}</strong>.</p>
      <div style="background:#f9f9f9;padding:16px;border-radius:8px;white-space:pre-wrap">{offer_text}</div>
      <br>
      <p>Please find the official offer letter attached as a PDF.</p>
      <p>Kindly confirm your acceptance by replying to this email.</p>
      <p style="color:#888;font-size:12px">HR Team · {COMPANY_NAME}</p>
    </body></html>
    """
    _send(candidate_email, subject, body, attachment_path=pdf_path)
    return True


# ── 4. Send regret email to candidate ────────────────────────────────────
def send_regret_email(
    candidate_name: str,
    candidate_email: str,
    role_title: str,
):
    subject = f"Update on your application — {role_title} at {COMPANY_NAME}"
    body = f"""
    <html><body style="font-family:Arial,sans-serif;color:#333">
      <h2 style="color:#ef4444">Application Update</h2>
      <p>Dear <strong>{candidate_name}</strong>,</p>
      <p>Thank you for taking the time to interview for the <strong>{role_title}</strong> role at <strong>{COMPANY_NAME}</strong>.</p>
      <p>After careful consideration, we have decided to move forward with another candidate whose experience more closely matches our current needs.</p>
      <p>We truly appreciate your interest and the time you invested. We will keep your profile in mind for future opportunities.</p>
      <p>We wish you all the best in your career journey.</p>
      <p style="color:#888;font-size:12px">HR Team · {COMPANY_NAME}</p>
    </body></html>
    """
    _send(candidate_email, subject, body)
    return True


# ── 5. Send rejection email (screening stage) ────────────────────────────
def send_screening_rejection(
    candidate_name: str,
    candidate_email: str,
    role_title: str,
):
    subject = f"Application Status — {role_title} at {COMPANY_NAME}"
    body = f"""
    <html><body style="font-family:Arial,sans-serif;color:#333">
      <h2>Application Status Update</h2>
      <p>Dear <strong>{candidate_name}</strong>,</p>
      <p>Thank you for applying for the <strong>{role_title}</strong> position at <strong>{COMPANY_NAME}</strong>.</p>
      <p>After reviewing your profile, we regret to inform you that we will not be moving forward with your application at this time.</p>
      <p>We appreciate your interest and encourage you to apply for future openings.</p>
      <p style="color:#888;font-size:12px">HR Team · {COMPANY_NAME}</p>
    </body></html>
    """
    _send(candidate_email, subject, body)
    return True