from langgraph.graph import StateGraph, END

from state import HiringState
from nodes import (
    hiring_request_node,
    create_jd_node,
    check_approval_node,
    post_jd_node,
    wait_monitor_node,
    check_application_threshold_node,
    resume_upload_node,
    ai_resume_screening_node,
    auto_reject_node,
    candidate_analysis_node,
    interview_scheduling_node,
    conduct_interview_node,
    offer_renegotiation_node,
    regret_email_node,
    onboarding_node,
)
from edges import (
    route_jd_approval,
    route_application_threshold,
    route_screening_threshold,
    route_after_auto_reject,
    route_interview_results,
    route_after_regret_email,
    route_offer_accepted,
)


def build_graph() -> StateGraph:
    graph = StateGraph(HiringState)

    # ── Add Nodes ──────────────────────────────────────────────────────────
    graph.add_node("hiring_request",              hiring_request_node)
    graph.add_node("create_jd",                   create_jd_node)
    graph.add_node("check_approval",              check_approval_node)
    graph.add_node("post_jd",                     post_jd_node)
    graph.add_node("wait_monitor",                wait_monitor_node)
    graph.add_node("check_application_threshold", check_application_threshold_node)
    graph.add_node("resume_upload",               resume_upload_node)
    graph.add_node("ai_resume_screening",         ai_resume_screening_node)
    graph.add_node("auto_reject",                 auto_reject_node)
    graph.add_node("candidate_analysis",          candidate_analysis_node)
    graph.add_node("interview_scheduling",        interview_scheduling_node)
    graph.add_node("conduct_interview",           conduct_interview_node)
    graph.add_node("regret_email",                regret_email_node)
    graph.add_node("offer_renegotiation",         offer_renegotiation_node)
    graph.add_node("onboarding",                  onboarding_node)

    # ── Entry Point ────────────────────────────────────────────────────────
    graph.set_entry_point("hiring_request")

    # ── Linear Edges ──────────────────────────────────────────────────────
    graph.add_edge("hiring_request", "create_jd")
    graph.add_edge("create_jd",      "check_approval")
    graph.add_edge("post_jd",        "wait_monitor")
    graph.add_edge("wait_monitor",   "check_application_threshold")
    graph.add_edge("resume_upload",  "ai_resume_screening")
    graph.add_edge("interview_scheduling", "conduct_interview")
    graph.add_edge("onboarding",     END)

    # ── Conditional Edges ─────────────────────────────────────────────────

    # JD approval loop (reject → revise | approve → post)
    graph.add_conditional_edges(
        "check_approval",
        route_jd_approval,
        {
            "create_jd": "create_jd",
            "post_jd":   "post_jd",
        },
    )

    # Application threshold (too few → re-post | enough → upload resumes)
    graph.add_conditional_edges(
        "check_application_threshold",
        route_application_threshold,
        {
            "resume_upload": "resume_upload",
            "post_jd":       "post_jd",
        },
    )

    # Screening (shortlisted → auto_reject then analysis | none → end)
    graph.add_conditional_edges(
        "ai_resume_screening",
        route_screening_threshold,
        {
            "auto_reject":       "auto_reject",
            "end_no_candidates": END,
        },
    )

    # After auto-reject → always continue to analysis
    graph.add_conditional_edges(
        "auto_reject",
        route_after_auto_reject,
        {
            "candidate_analysis": "candidate_analysis",
        },
    )

    # After candidate analysis → scheduling
    graph.add_edge("candidate_analysis", "interview_scheduling")

    # After interview → regret emails + offer | no selection → end
    graph.add_conditional_edges(
        "conduct_interview",
        route_interview_results,
        {
            "regret_email":   "regret_email",
            "end_no_selection": END,
        },
    )

    # After regret emails → offer
    graph.add_conditional_edges(
        "regret_email",
        route_after_regret_email,
        {
            "offer_renegotiation": "offer_renegotiation",
        },
    )

    # Offer accepted → onboard | declined → renegotiate | max → end
    graph.add_conditional_edges(
        "offer_renegotiation",
        route_offer_accepted,
        {
            "onboarding":      "onboarding",
            "offer_renegotiation": "offer_renegotiation",
            "end_offer_failed": END,
        },
    )

    return graph.compile()