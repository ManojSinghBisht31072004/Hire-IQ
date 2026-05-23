# test_full.py
from calendar_service import create_interview_event, parse_datetime
from email_service import send_interview_invite

# Step 1 - Create calendar event
result = create_interview_event(
    candidate_name     = "Manoj",
    candidate_email    = "manoj.31072004.engg@gmail.com",
    role_title         = "Senior Python Backend Developer",
    interview_datetime = parse_datetime("2026-05-26", "10:00"),
    duration_minutes   = 60,
)

print("Meet Link:", result["meet_link"])

# Step 2 - Send email with meet link
send_interview_invite(
    candidate_name  = "Manoj",
    candidate_email = "manoj.31072004.engg@gmail.com",
    role_title      = "Senior Python Backend Developer",
    slot            = "23 May 2026 12:00 AM",
    meet_link       = result["meet_link"],
)

print("Done! Check your inbox.")