from typing import TypedDict, List, Optional


class HiringState(TypedDict):
    # Role Info
    role_title: str
    role_requirements: str

    # JD
    job_description: str
    jd_approved: bool
    jd_revision_count: int

    # Posting
    jd_posted: bool
    application_count: int
    repost_count: int

    # Resumes
    resumes: List[dict]
    screened_candidates: List[dict]
    shortlisted: List[dict]

    # Analysis
    candidate_analyses: List[dict]

    # Scheduling
    interview_slots: List[dict]

    # Interview
    interview_results: List[dict]

    # Offer
    selected_candidate: Optional[dict]
    offer_accepted: bool
    renegotiation_count: int

    # Onboarding
    onboarding_info: str

    # Log
    pipeline_log: List[str]