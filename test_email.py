# test_email.py
from email_service import send_interview_invite

send_interview_invite(
    candidate_name  = "Manoj",
    candidate_email = "manoj.31072004.engg@gmail.com",
    role_title      = "Senior Python Backend Developer",
    slot            = "25 May 2026 10:00 AM",
    meet_link       = "https://meet.google.com/test-link",
)
print("Email sent successfully!")