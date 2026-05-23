import random
from state import HiringState
from utils import call_llm, log
from config import SCREENING_THRESHOLD, MIN_APPLICATION_COUNT


# ── Node 1: Hiring Request ──────────────────────────────────────────────────
def hiring_request_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 1: Hiring Request")
    print("=" * 60)
    log(state, f"Hiring request received for role: {state['role_title']}")
    return state


# ── Node 2: Create JD ──────────────────────────────────────────────────────
def create_jd_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 2: Create Job Description")
    print("=" * 60)

    revision = state.get("jd_revision_count", 0)
    feedback_note = ""
    if revision > 0:
        feedback_note = (
            f"This is revision #{revision}. "
            "Make it more detailed, clearer, and more appealing to candidates."
        )

    jd = call_llm(
        system=(
            "You are an expert HR professional. "
            "Write a clear, professional job description. "
            "Include: Role Summary, Key Responsibilities (5 bullet points), "
            "Required Skills (5 bullet points), Nice-to-Have Skills (3 bullet points), "
            "and Benefits. Keep it under 400 words."
        ),
        user=(
            f"Role Title: {state['role_title']}\n"
            f"Requirements: {state['role_requirements']}\n"
            f"{feedback_note}"
        ),
    )

    state["job_description"] = jd
    log(state, f"JD created (revision #{revision}).")
    print(f"\n  Generated JD (preview):\n{jd[:400]}...\n")
    return state


# ── Node 3: Check JD Approval (Human-in-loop) ─────────────────────────────
def check_approval_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 3: JD Approval — Human-in-Loop")
    print("=" * 60)
    print(f"\n  Full JD:\n{state['job_description']}\n")

    answer = input("  Approve this JD? (yes/no): ").strip().lower()
    approved = answer in ("yes", "y")
    state["jd_approved"] = approved

    if not approved:
        state["jd_revision_count"] = state.get("jd_revision_count", 0) + 1
        log(state, f"JD rejected. Revision #{state['jd_revision_count']} requested.")
    else:
        log(state, "JD approved by HR.")
    return state


# ── Node 4: Post JD ────────────────────────────────────────────────────────
def post_jd_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 4: Post JD to Job Platforms")
    print("=" * 60)

    platforms = ["LinkedIn", "Naukri", "Indeed", "Company Website", "Glassdoor"]
    print(f"  Posting to: {', '.join(platforms)}")
    state["jd_posted"] = True
    log(state, f"JD posted to: {', '.join(platforms)}")
    return state


# ── Node 5: Wait / Monitor Applications ───────────────────────────────────
def wait_monitor_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 5: Wait & Monitor Applications (7-day window)")
    print("=" * 60)

    simulated_count = random.randint(2, 15)
    state["application_count"] = simulated_count
    log(state, f"Monitoring ended. Applications received: {simulated_count}")
    print(f"  Applications received: {simulated_count}")
    return state


# ── Node 6: Check Application Threshold ───────────────────────────────────
def check_application_threshold_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 6: Check Application Threshold")
    print("=" * 60)

    count = state.get("application_count", 0)
    repost = state.get("repost_count", 0)

    if count < MIN_APPLICATION_COUNT:
        state["repost_count"] = repost + 1
        log(state, f"Insufficient applications ({count}). Re-posting JD (#{state['repost_count']}).")
        print(f"  Only {count} applications. Triggering re-post...")
    else:
        log(state, f"Sufficient applications ({count}). Moving to resume screening.")
        print(f"  {count} applications received. Proceeding...")
    return state


# ── Node 7: Resume Upload ──────────────────────────────────────────────────
def resume_upload_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 7: Resume Upload")
    print("=" * 60)

    # Simulated candidate resumes
    state["resumes"] = [
        {
            "name": "Priya Sharma",
            "resume_text": (
                "5 years Python experience. Worked at TCS and Infosys. "
                "Skills: Python, Django, REST APIs, PostgreSQL, Docker, AWS. "
                "B.Tech Computer Science. Led team of 4 developers."
            ),
        },
        {
            "name": "Rahul Verma",
            "resume_text": (
                "2 years experience. Fresh out of college internship. "
                "Skills: Python basics, HTML, CSS, MySQL. "
                "No professional project management experience."
            ),
        },
        {
            "name": "Ananya Singh",
            "resume_text": (
                "8 years software development. Ex-Amazon and Flipkart. "
                "Skills: Python, FastAPI, Microservices, Kubernetes, CI/CD, Kafka. "
                "M.Tech IIT Delhi. Architect-level experience."
            ),
        },
        {
            "name": "Vikram Nair",
            "resume_text": (
                "4 years backend development. "
                "Skills: Python, Flask, MongoDB, Redis, Linux, Git. "
                "B.E. NIT. Delivered 3 production services."
            ),
        },
    ]

    log(state, f"{len(state['resumes'])} resumes uploaded for screening.")
    print(f"  {len(state['resumes'])} resumes uploaded.")
    return state


# ── Node 8: AI Resume Screening ───────────────────────────────────────────
def ai_resume_screening_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 8: AI Resume Screening")
    print("=" * 60)

    screened = []
    for candidate in state["resumes"]:
        response = call_llm(
            system=(
                "You are an AI recruiter. Given a job description and a resume, "
                "return ONLY a JSON object with keys: "
                "'score' (integer 0-100), 'summary' (string, max 30 words), "
                "'strengths' (list of 2 strings), 'weaknesses' (list of 1 string). "
                "No markdown, no extra text."
            ),
            user=(
                f"Job Description:\n{state['job_description']}\n\n"
                f"Resume of {candidate['name']}:\n{candidate['resume_text']}"
            ),
        )

        try:
            clean = response.strip().strip("```json").strip("```").strip()
            result = eval(clean)
        except Exception:
            result = {"score": 50, "summary": "Could not parse.", "strengths": [], "weaknesses": []}

        screened.append({**candidate, **result})
        print(f"  {candidate['name']} — Score: {result.get('score', 'N/A')}")

    screened.sort(key=lambda x: x.get("score", 0), reverse=True)
    state["screened_candidates"] = screened

    shortlisted = [c for c in screened if c.get("score", 0) >= SCREENING_THRESHOLD]
    state["shortlisted"] = shortlisted

    log(state, f"Screened {len(screened)} resumes. Shortlisted: {len(shortlisted)}.")
    print(f"\n  Shortlisted {len(shortlisted)} candidate(s) above score {SCREENING_THRESHOLD}.")
    return state


# ── Node 8b: Auto-Reject Below Threshold ──────────────────────────────────
def auto_reject_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 8b: Auto-Reject (Below Threshold)")
    print("=" * 60)

    rejected = [c for c in state["screened_candidates"] if c.get("score", 0) < SCREENING_THRESHOLD]
    for c in rejected:
        print(f"  Rejection email sent to: {c['name']} (Score: {c.get('score')})")
        log(state, f"Rejection email sent to {c['name']} (score {c.get('score')}).")
    return state


# ── Node 9: Candidate Analysis ────────────────────────────────────────────
def candidate_analysis_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 9: Candidate Analysis")
    print("=" * 60)

    analyses = []
    for candidate in state["shortlisted"]:
        analysis = call_llm(
            system=(
                "You are an HR analyst. Analyze this candidate for the role. "
                "Return ONLY JSON with keys: "
                "'skills_gap' (list of 2 missing skills), "
                "'fit_score' (integer 0-100), "
                "'profile_insight' (string, max 40 words), "
                "'recommended_interview_focus' (string, max 20 words). "
                "No markdown, no extra text."
            ),
            user=(
                f"Role: {state['role_title']}\n"
                f"JD: {state['job_description'][:300]}\n\n"
                f"Candidate: {candidate['name']}\n"
                f"Resume: {candidate['resume_text']}\n"
                f"Screening Score: {candidate.get('score')}"
            ),
        )

        try:
            clean = analysis.strip().strip("```json").strip("```").strip()
            result = eval(clean)
        except Exception:
            result = {
                "skills_gap": [],
                "fit_score": candidate.get("score", 50),
                "profile_insight": "Analysis unavailable.",
                "recommended_interview_focus": "General technical assessment.",
            }

        analyses.append({**candidate, **result})
        print(f"  {candidate['name']} — Fit Score: {result.get('fit_score')} | Gap: {result.get('skills_gap')}")

    state["candidate_analyses"] = analyses
    log(state, f"Deep analysis completed for {len(analyses)} shortlisted candidate(s).")
    return state


# ── Node 10: Interview Scheduling ─────────────────────────────────────────
def interview_scheduling_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 10: Interview Scheduling")
    print("=" * 60)

    slots = []
    days = ["Monday 10:00 AM", "Monday 2:00 PM", "Tuesday 11:00 AM", "Wednesday 3:00 PM"]
    for i, candidate in enumerate(state["candidate_analyses"]):
        slot = {
            "name": candidate["name"],
            "slot": days[i % len(days)],
            "platform": "Google Meet",
            "calendar_invite_sent": True,
        }
        slots.append(slot)
        print(f"  {candidate['name']} — Scheduled: {slot['slot']} via {slot['platform']}")
        log(state, f"Interview scheduled for {candidate['name']} on {slot['slot']}.")

    state["interview_slots"] = slots
    return state


# ── Node 11: Conduct Interview ────────────────────────────────────────────
def conduct_interview_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 11: Conduct Interview & Collect Feedback")
    print("=" * 60)

    results = []
    for candidate in state["candidate_analyses"]:
        feedback = call_llm(
            system=(
                "You are a technical interviewer. Simulate a brief interview outcome. "
                "Return ONLY JSON with keys: "
                "'technical_score' (integer 0-100), "
                "'communication_score' (integer 0-100), "
                "'overall_feedback' (string, max 40 words), "
                "'recommendation' (string: 'select' or 'reject'). "
                "No markdown, no extra text."
            ),
            user=(
                f"Role: {state['role_title']}\n"
                f"Candidate: {candidate['name']}\n"
                f"Profile Insight: {candidate.get('profile_insight', '')}\n"
                f"Interview Focus: {candidate.get('recommended_interview_focus', '')}"
            ),
        )

        try:
            clean = feedback.strip().strip("```json").strip("```").strip()
            result = eval(clean)
        except Exception:
            result = {
                "technical_score": 70,
                "communication_score": 70,
                "overall_feedback": "Good candidate.",
                "recommendation": "select",
            }

        results.append({**candidate, **result})
        print(
            f"  {candidate['name']} — Tech: {result.get('technical_score')} | "
            f"Comm: {result.get('communication_score')} | "
            f"Recommendation: {result.get('recommendation').upper()}"
        )
        log(state, f"Interview done for {candidate['name']}: {result.get('recommendation')}.")

    state["interview_results"] = results
    return state


# ── Node 12a: Offer & Renegotiation ───────────────────────────────────────
def offer_renegotiation_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 12a: Offer Letter & Renegotiation")
    print("=" * 60)

    selected = state.get("selected_candidate")
    renegotiation_count = state.get("renegotiation_count", 0)

    offer_letter = call_llm(
        system=(
            "You are an HR manager. Write a professional offer letter. "
            "Include: greeting, role, salary range (INR), joining date, "
            "and a warm closing. Keep it under 200 words."
        ),
        user=(
            f"Candidate: {selected['name']}\n"
            f"Role: {state['role_title']}\n"
            f"Renegotiation round: {renegotiation_count}"
        ),
    )

    print(f"\n  Offer Letter for {selected['name']}:\n{offer_letter}\n")
    log(state, f"Offer letter sent to {selected['name']} (round {renegotiation_count}).")

    # Simulate candidate response
    accepted = random.choice([True, True, False])  # 66% acceptance
    state["offer_accepted"] = accepted

    if accepted:
        print(f"  {selected['name']} ACCEPTED the offer!")
        log(state, f"{selected['name']} accepted the offer.")
    else:
        state["renegotiation_count"] = renegotiation_count + 1
        print(f"  {selected['name']} declined. Renegotiation #{state['renegotiation_count']}...")
        log(state, f"{selected['name']} declined. Renegotiation #{state['renegotiation_count']}.")

    return state


# ── Node 12b: Regret Email ─────────────────────────────────────────────────
def regret_email_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 12b: Regret Email")
    print("=" * 60)

    rejected_after_interview = [
        r for r in state["interview_results"]
        if r.get("recommendation") == "reject"
    ]

    for candidate in rejected_after_interview:
        print(f"  Regret email sent to: {candidate['name']}")
        log(state, f"Regret email sent to {candidate['name']}.")
    return state


# ── Node 13: Onboarding ───────────────────────────────────────────────────
def onboarding_node(state: HiringState) -> HiringState:
    print("\n" + "=" * 60)
    print("NODE 13: Onboarding")
    print("=" * 60)

    selected = state.get("selected_candidate")

    onboarding = call_llm(
        system=(
            "You are an HR onboarding specialist. "
            "Write a brief onboarding plan. Include: welcome note, "
            "Day 1 schedule, tools access (email, Slack, Jira, GitHub), "
            "KT sessions, and buddy assignment. Keep it under 200 words."
        ),
        user=(
            f"New Hire: {selected['name']}\n"
            f"Role: {state['role_title']}"
        ),
    )

    state["onboarding_info"] = onboarding
    print(f"\n  Onboarding Plan:\n{onboarding}\n")
    log(state, f"Onboarding initiated for {selected['name']}.")
    return state