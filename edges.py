from config import MAX_JD_REVISIONS, MAX_RENEGOTIATIONS


def route_jd_approval(state: dict) -> str:
    """After check_approval_node: loop back to create_jd or move forward."""
    if state.get("jd_approved"):
        return "post_jd"
    if state.get("jd_revision_count", 0) >= MAX_JD_REVISIONS:
        print(f"\n  Max JD revisions ({MAX_JD_REVISIONS}) reached. Auto-approving.")
        return "post_jd"
    return "create_jd"


def route_application_threshold(state: dict) -> str:
    """After check_application_threshold_node: re-post or proceed."""
    from config import MIN_APPLICATION_COUNT
    if state.get("application_count", 0) >= MIN_APPLICATION_COUNT:
        return "resume_upload"
    if state.get("repost_count", 0) >= 2:
        print("\n  Max re-posts reached. Proceeding with available applications.")
        return "resume_upload"
    return "post_jd"


def route_screening_threshold(state: dict) -> str:
    """After ai_resume_screening_node: check if anyone was shortlisted."""
    if state.get("shortlisted"):
        return "auto_reject"   # auto-reject low scorers, then continue
    return "end_no_candidates"


def route_after_auto_reject(state: dict) -> str:
    """Always proceed to candidate analysis after sending rejections."""
    return "candidate_analysis"


def route_interview_results(state: dict) -> str:
    """After conduct_interview_node: pick best candidate or end."""
    results = state.get("interview_results", [])
    selected_list = [r for r in results if r.get("recommendation") == "select"]

    if selected_list:
        # Pick highest technical score
        best = max(selected_list, key=lambda x: x.get("technical_score", 0))
        state["selected_candidate"] = best
        print(f"\n  Best candidate selected: {best['name']}")
        return "regret_email"   # send regret to others, then offer
    return "end_no_selection"


def route_after_regret_email(state: dict) -> str:
    """Move to offer after sending regret emails."""
    return "offer_renegotiation"


def route_offer_accepted(state: dict) -> str:
    """After offer_renegotiation_node: onboard or renegotiate."""
    if state.get("offer_accepted"):
        return "onboarding"
    if state.get("renegotiation_count", 0) >= MAX_RENEGOTIATIONS:
        print(f"\n  Max renegotiations ({MAX_RENEGOTIATIONS}) reached. Ending pipeline.")
        return "end_offer_failed"
    return "offer_renegotiation"