"""
calendar_service.py
Creates Google Calendar events with Google Meet links.
Meet link is always generated — candidate email is optional.
"""

import os
from datetime import datetime, timedelta

from dotenv import load_dotenv
from googleapiclient.discovery import build

from drive_service import get_credentials

load_dotenv()

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
COMPANY_NAME = os.getenv("COMPANY_NAME", "Our Company")


def get_calendar_service():
    return build("calendar", "v3", credentials=get_credentials())


def create_interview_event(
    candidate_name: str,
    candidate_email: str,
    role_title: str,
    interview_datetime: datetime,
    duration_minutes: int = 60,
) -> dict:
    """
    Create a Google Calendar event with Google Meet link.
    candidate_email is optional — Meet link is always generated.
    Returns dict with event_id, event_link, meet_link, start_time, end_time.
    """

    service = get_calendar_service()

    start_time = interview_datetime.isoformat()
    end_time   = (
        interview_datetime + timedelta(minutes=duration_minutes)
    ).isoformat()

    # ── Attendees — always include sender so Meet link is guaranteed ───────
    attendees = [{"email": SENDER_EMAIL}]
    if candidate_email and candidate_email.strip():
        attendees.append({"email": candidate_email.strip()})

    event = {
        "summary": f"Interview — {candidate_name} | {role_title}",

        "description": (
            f"Interview for the position of {role_title} at {COMPANY_NAME}.\n\n"
            f"Candidate : {candidate_name}\n"
            f"Email     : {candidate_email or 'N/A'}\n\n"
            f"Please join using the Google Meet link."
        ),

        "start": {
            "dateTime": start_time,
            "timeZone": "Asia/Kolkata",
        },

        "end": {
            "dateTime": end_time,
            "timeZone": "Asia/Kolkata",
        },

        "attendees": attendees,

        # ── This is what creates the Meet link ─────────────────────────────
        "conferenceData": {
            "createRequest": {
                "requestId": (
                    f"hire-{candidate_name.replace(' ', '-')}-"
                    f"{int(datetime.now().timestamp())}"
                ),
                "conferenceSolutionKey": {"type": "hangoutsMeet"},
            }
        },

        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "email", "minutes": 60},
                {"method": "popup", "minutes": 15},
            ],
        },
    }

    # ── Insert event — conferenceDataVersion=1 is REQUIRED for Meet link ───
    created_event = service.events().insert(
        calendarId="primary",
        body=event,
        conferenceDataVersion=1,
        sendUpdates="all",
    ).execute()

    meet_link  = created_event.get("hangoutLink", "")
    event_link = created_event.get("htmlLink", "")

    # ── If Meet link missing on insert, fetch event again ──────────────────
    if not meet_link:
        fetched   = service.events().get(
            calendarId="primary",
            eventId=created_event["id"],
        ).execute()
        meet_link = fetched.get("hangoutLink", "")

    # ── Last resort fallback ───────────────────────────────────────────────
    if not meet_link:
        meet_link = (
            f"https://calendar.google.com/calendar/r/eventedit"
            f"?eid={created_event['id']}"
        )

    return {
        "event_id":   created_event["id"],
        "event_link": event_link,
        "meet_link":  meet_link,
        "start_time": start_time,
        "end_time":   end_time,
    }


def parse_datetime(date_str: str, time_str: str) -> datetime:
    """
    Parse date 'YYYY-MM-DD' and time 'HH:MM' into datetime.
    """
    return datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")