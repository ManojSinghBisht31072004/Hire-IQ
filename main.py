"""
Smart Hiring Assistant
======================
Run:
    pip install -r requirements.txt
    # Add your Gemini API key to .env
    python main.py
"""

from graph import build_graph
from state import HiringState


def main():
    print("\n" + "=" * 60)
    print("   SMART HIRING ASSISTANT — AI-Powered Recruitment Pipeline")
    print("=" * 60)

    # ── Initial State ──────────────────────────────────────────────────────
    initial_state: HiringState = {
        # Role
        "role_title": "Senior Python Backend Developer",
        "role_requirements": (
            "5+ years of Python experience. "
            "Strong knowledge of FastAPI or Django. "
            "Experience with PostgreSQL, Redis, Docker, and AWS. "
            "Good communication skills. "
            "Prior experience leading a small team preferred."
        ),

        # JD
        "job_description": "",
        "jd_approved": False,
        "jd_revision_count": 0,

        # Posting
        "jd_posted": False,
        "application_count": 0,
        "repost_count": 0,

        # Resumes
        "resumes": [],
        "screened_candidates": [],
        "shortlisted": [],

        # Analysis
        "candidate_analyses": [],

        # Scheduling
        "interview_slots": [],

        # Interview
        "interview_results": [],

        # Offer
        "selected_candidate": None,
        "offer_accepted": False,
        "renegotiation_count": 0,

        # Onboarding
        "onboarding_info": "",

        # Log
        "pipeline_log": [],
    }

    # ── Build & Run Graph ──────────────────────────────────────────────────
    app = build_graph()
    final_state = app.invoke(initial_state)

    # ── Summary ────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("   PIPELINE COMPLETE — Summary Log")
    print("=" * 60)
    for i, entry in enumerate(final_state.get("pipeline_log", []), 1):
        print(f"  {i:02d}. {entry}")

    selected = final_state.get("selected_candidate")
    if selected and final_state.get("offer_accepted"):
        print(f"\n  ✅  Hired: {selected['name']} for {final_state['role_title']}")
    else:
        print("\n  ⚠️  Pipeline ended without a successful hire.")

    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()