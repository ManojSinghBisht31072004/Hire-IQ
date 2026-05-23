# test_calendar.py
from calendar_service import create_interview_event, parse_datetime

result = create_interview_event(
    candidate_name   = "Manoj",
    candidate_email  = "manoj.31072004.engg@gmail.com",
    role_title       = "Senior Python Backend Developer",
    interview_datetime = parse_datetime("2026-05-26", "10:00"),
    duration_minutes = 60,
)

print("Event Link:", result["event_link"])
print("Meet Link:",  result["meet_link"])
print("Start:",      result["start_time"])