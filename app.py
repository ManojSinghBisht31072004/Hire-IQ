"""
Smart Hiring Assistant — Full Streamlit Dashboard
==================================================
Run: streamlit run app.py
"""

import os
import time
import threading
import datetime
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Hiring Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
[data-testid="stAppViewContainer"]{background:#0f1117}
[data-testid="stSidebar"]{background:#1a1d27;border-right:1px solid #2d2f3e}
.node-card{background:#1e2130;border:1px solid #2d2f3e;border-radius:12px;padding:14px 18px;margin-bottom:8px}
.node-card.active{border-color:#4f8ef7;box-shadow:0 0 12px #4f8ef730}
.node-card.done{border-color:#22c55e}
.node-card.waiting{border-color:#f59e0b}
.badge{display:inline-block;padding:2px 10px;border-radius:20px;font-size:11px;font-weight:600}
.badge-active{background:#4f8ef720;color:#4f8ef7;border:1px solid #4f8ef7}
.badge-done{background:#22c55e20;color:#22c55e;border:1px solid #22c55e}
.badge-waiting{background:#f59e0b20;color:#f59e0b;border:1px solid #f59e0b}
.badge-pending{background:#6b728020;color:#9ca3af;border:1px solid #374151}
.stat-box{background:#1e2130;border:1px solid #2d2f3e;border-radius:10px;padding:14px;text-align:center}
.stat-num{font-size:28px;font-weight:700;color:#f0f4ff}
.stat-lbl{font-size:11px;color:#6b7280;margin-top:2px}
.log-line{font-family:monospace;font-size:12px;color:#a0aec0;padding:3px 0;border-bottom:1px solid #2d2f3e22}
.log-line span{color:#4f8ef7}
h1,h2,h3,h4{color:#f0f4ff!important}
p,li{color:#c9d1e0}
.stTextInput>div>div>input,.stTextArea>div>div>textarea{background:#1e2130!important;color:#f0f4ff!important;border:1px solid #2d2f3e!important;border-radius:8px!important}
.stButton>button{background:linear-gradient(135deg,#4f8ef7,#7c3aed);color:#fff;border:none;border-radius:8px;font-weight:600;padding:8px 24px}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
PIPELINE_NODES = [
    ("hiring_request",              "Hiring Request",              "📋"),
    ("create_jd",                   "Create Job Description",      "✍️"),
    ("check_approval",              "JD Approval",                 "👤"),
    ("post_jd",                     "Post JD",                     "📢"),
    ("wait_monitor",                "Wait & Monitor",              "⏳"),
    ("resume_screening",            "AI Resume Screening",         "🤖"),
    ("candidate_analysis",          "Candidate Analysis",          "🔍"),
    ("interview_scheduling",        "Interview Scheduling",        "📅"),
    ("conduct_interview",           "Conduct Interview",           "🎤"),
    ("hr_decision",                 "HR Decision",                 "👔"),
    ("offer_letter",                "Offer Letter",                "💼"),
    ("onboarding",                  "Onboarding",                  "🎉"),
]

PORTAL_OPTIONS = ["HR Email", "Dashboard", "LinkedIn (Manual)", "Indeed (Manual)", "Naukri (Manual)", "Telegram Channel"]

def init():
    defs = {
        "pipeline_started": False,
        "pipeline_done": False,
        "node_statuses": {n[0]: "pending" for n in PIPELINE_NODES},
        "pipeline_log": [],
        "role_title": "Senior Python Backend Developer",
        "role_requirements": "5+ years Python. FastAPI or Django. PostgreSQL, Redis, Docker, AWS. Team lead experience preferred.",
        "job_description": "",
        "jd_approved": False,
        "jd_approval_needed": False,
        "selected_portals": ["HR Email", "Dashboard"],
        "jd_posted": False,
        "wait_duration": 2,
        "wait_unit": "Minutes",
        "wait_done": False,
        "candidates": [],
        "shortlisted": [],
        "interview_slots": {},
        "meet_links": {},
        "invite_sent": {},
        "interview_results": {},
        "hr_decisions": {},
        "offer_sent": {},
        "regret_sent": {},
        "hired": None,
        "error": None,
        "candidate_count": 0,
        "gemini_jd": "",
    }
    for k, v in defs.items():
        if k not in st.session_state:
            st.session_state[k] = v

init()

def add_log(msg):
    ts = time.strftime("%H:%M:%S")
    st.session_state.pipeline_log.append(f"[{ts}] {msg}")

def set_node(key, status):
    st.session_state.node_statuses[key] = status

def score_color(s):
    if s >= 80: return "#22c55e"
    if s >= 60: return "#f59e0b"
    return "#ef4444"

# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🤖 Smart Hiring")
    st.markdown("### Pipeline Tracker")
    st.markdown("---")
    for key, label, icon in PIPELINE_NODES:
        status = st.session_state.node_statuses[key]
        badge_map = {"active":"badge-active","done":"badge-done","waiting":"badge-waiting","pending":"badge-pending"}
        label_map = {"active":"ACTIVE","done":"DONE","waiting":"NEEDS INPUT","pending":"PENDING"}
        st.markdown(f"""
        <div class="node-card {status}">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span style="font-size:12px;color:#e2e8f0">{icon} {label}</span>
            <span class="badge {badge_map[status]}">{label_map[status]}</span>
          </div>
        </div>""", unsafe_allow_html=True)
    st.markdown("---")
    done  = sum(1 for v in st.session_state.node_statuses.values() if v=="done")
    total = len(PIPELINE_NODES)
    st.progress(done/total)
    st.caption(f"{done}/{total} nodes complete")
    if st.session_state.hired:
        st.success(f"✅ Hired: **{st.session_state.hired}**")

# ─────────────────────────────────────────────────────────────────────────────
# Tabs
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("# 🤖 Smart Hiring Assistant")
st.markdown("AI-powered recruitment pipeline · LangGraph + Gemini 2.0")
st.markdown("---")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🚀 Pipeline",
    "📄 JD & Post",
    "⏳ Wait & Candidates",
    "📅 Interviews",
    "👔 HR Decision",
    "📋 Log",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Pipeline Start
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    col1, col2 = st.columns([3,2])
    with col1:
        st.markdown("### Role Configuration")
        role_title = st.text_input("Role Title", value=st.session_state.role_title, disabled=st.session_state.pipeline_started)
        role_req   = st.text_area("Role Requirements", value=st.session_state.role_requirements, height=120, disabled=st.session_state.pipeline_started)

        if not st.session_state.pipeline_started:
            if st.button("▶ Start Pipeline", use_container_width=True):
                st.session_state.role_title        = role_title
                st.session_state.role_requirements = role_req
                st.session_state.pipeline_started  = True
                set_node("hiring_request", "done")
                add_log(f"Pipeline started: {role_title}")

                # Generate JD via Gemini
                set_node("create_jd", "active")
                add_log("Generating JD with Gemini...")
                try:
                    from utils import call_llm
                    jd = call_llm(
                        system="You are an expert HR professional. Write a clear professional job description. Include: Role Summary, Key Responsibilities (5 points), Required Skills (5 points), Nice-to-Have (3 points), Benefits. Under 400 words.",
                        user=f"Role: {role_title}\nRequirements: {role_req}"
                    )
                    st.session_state.job_description = jd
                    st.session_state.gemini_jd = jd
                    set_node("create_jd", "done")
                    set_node("check_approval", "waiting")
                    st.session_state.jd_approval_needed = True
                    add_log("JD generated. Awaiting HR approval.")
                except Exception as e:
                    st.session_state.error = str(e)
                    add_log(f"ERROR: {e}")
                st.rerun()

        else:
            if st.button("🔄 Restart", use_container_width=True):
                for k in list(st.session_state.keys()):
                    del st.session_state[k]
                st.rerun()
            if st.session_state.error:
                st.error(f"**Error:** {st.session_state.error}")

        # Google Form link display
        form_link = os.getenv("GOOGLE_FORM_LINK","")
        if form_link:
            st.markdown("### 📋 Candidate Application Form")
            st.markdown(f"""
            <div class="node-card" style="border-color:#4f8ef7">
              <p style="color:#9ca3af;font-size:12px;margin:0">Share this link with candidates:</p>
              <a href="{form_link}" target="_blank" style="color:#4f8ef7;font-size:14px;font-weight:600">{form_link}</a>
            </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("### Stats")
        stats = [
            ("Candidates", st.session_state.candidate_count, "📥"),
            ("Shortlisted", len(st.session_state.shortlisted), "✅"),
            ("Interviews", len(st.session_state.interview_slots), "🎤"),
            ("Hired", 1 if st.session_state.hired else 0, "🎉"),
        ]
        c1,c2 = st.columns(2)
        for i,(lbl,val,ico) in enumerate(stats):
            with (c1 if i%2==0 else c2):
                st.markdown(f"""
                <div class="stat-box" style="margin-bottom:10px">
                  <div style="font-size:20px">{ico}</div>
                  <div class="stat-num">{val}</div>
                  <div class="stat-lbl">{lbl}</div>
                </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — JD & Post
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    jd = st.session_state.job_description

    if jd:
        st.markdown("### Generated Job Description")
        st.markdown(f"""
        <div class="node-card">
          <pre style="color:#e2e8f0;white-space:pre-wrap;font-family:inherit;font-size:13px;line-height:1.7">{jd}</pre>
        </div>""", unsafe_allow_html=True)

        # ── JD Approval ──────────────────────────────────────────────────
        if st.session_state.jd_approval_needed:
            st.markdown("### 👤 HR Approval")
            st.warning("Review the JD above then approve or request revision.")
            ca, cb = st.columns(2)
            with ca:
                if st.button("✅ Approve JD", use_container_width=True):
                    st.session_state.jd_approved        = True
                    st.session_state.jd_approval_needed = False
                    set_node("check_approval", "done")
                    set_node("post_jd", "waiting")
                    add_log("JD approved by HR.")
                    st.rerun()
            with cb:
                if st.button("❌ Reject & Revise", use_container_width=True):
                    add_log("JD rejected. Regenerating...")
                    set_node("create_jd", "active")
                    try:
                        from utils import call_llm
                        jd2 = call_llm(
                            system="You are an expert HR professional. Write a revised, more detailed and appealing job description. Include: Role Summary, Key Responsibilities (5 points), Required Skills (5 points), Nice-to-Have (3 points), Benefits. Under 400 words.",
                            user=f"Role: {st.session_state.role_title}\nRequirements: {st.session_state.role_requirements}\nThis is a revision — make it better."
                        )
                        st.session_state.job_description = jd2
                        set_node("create_jd", "done")
                        add_log("Revised JD generated.")
                    except Exception as e:
                        st.session_state.error = str(e)
                    st.rerun()

        # ── Post JD ──────────────────────────────────────────────────────
        elif st.session_state.jd_approved and not st.session_state.jd_posted:
            st.markdown("### 📢 Post Job Description")
            selected = st.multiselect(
                "Select portals to post JD:",
                PORTAL_OPTIONS,
                default=["HR Email","Dashboard"],
            )
            st.session_state.selected_portals = selected

            if st.button("📤 Post JD Now", use_container_width=True):
                set_node("post_jd", "active")
                add_log(f"Posting JD to: {', '.join(selected)}")

                if "HR Email" in selected:
                    try:
                        from email_service import send_jd_email
                        send_jd_email(st.session_state.role_title, st.session_state.job_description, selected)
                        add_log(f"JD emailed to {os.getenv('HR_EMAIL')}")
                    except Exception as e:
                        add_log(f"Email error: {e}")

                st.session_state.jd_posted = True
                set_node("post_jd", "done")
                set_node("wait_monitor", "waiting")
                add_log("JD posted successfully.")
                st.rerun()

        elif st.session_state.jd_posted:
            st.success(f"✅ JD posted to: {', '.join(st.session_state.selected_portals)}")

    else:
        st.info("Start the pipeline to generate the job description.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Wait & Candidates
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    if st.session_state.jd_posted:

        # ── Waiting Timer ────────────────────────────────────────────────
        if not st.session_state.wait_done:
            st.markdown("### ⏳ Waiting Period")
            col_d, col_u = st.columns([2,1])
            with col_d:
                wait_val = st.number_input("Duration", min_value=1, max_value=9999, value=st.session_state.wait_duration, step=1)
            with col_u:
                wait_unit = st.selectbox("Unit", ["Minutes","Hours","Days"], index=["Minutes","Hours","Days"].index(st.session_state.wait_unit))

            st.session_state.wait_duration = wait_val
            st.session_state.wait_unit     = wait_unit

            col_s, col_sk = st.columns(2)
            with col_s:
                if st.button("▶ Start Wait Timer"):
                    seconds = wait_val * {"Minutes":60,"Hours":3600,"Days":86400}[wait_unit]
                    add_log(f"Wait started: {wait_val} {wait_unit}")
                    progress = st.progress(0)
                    status_txt = st.empty()
                    for i in range(int(seconds)):
                        pct = (i+1)/seconds
                        remaining = int(seconds - i - 1)
                        mins, secs = divmod(remaining, 60)
                        status_txt.markdown(f"⏳ **Time remaining: {mins:02d}:{secs:02d}**")
                        progress.progress(pct)
                        time.sleep(1)
                    st.session_state.wait_done = True
                    set_node("wait_monitor", "done")
                    add_log("Wait period complete.")
                    st.rerun()
            with col_sk:
                if st.button("⏭ Skip Wait (Demo)"):
                    st.session_state.wait_done = True
                    set_node("wait_monitor", "done")
                    add_log("Wait skipped (demo mode).")
                    st.rerun()

        # ── Load Candidates ──────────────────────────────────────────────
        else:
            st.markdown("### 👥 Candidates from Google Form")


            col_r, col_s2 = st.columns([1,3])
            with col_r:
                if st.button("🔄 Load from Sheet"):
                    try:
                        from sheets_service import get_candidates_from_sheet, extract_file_id
                        from drive_service import copy_file_to_hiring_folder

                        candidates = get_candidates_from_sheet()

                        for c in candidates:
                            file_id = c.get("resume_file_id","")

                            if file_id:
                                try:
                                    # Auto-copy resume into your UPLOADED-RESUME folder
                                    result = copy_file_to_hiring_folder(file_id, c["name"])

                                    c["resume_link"] = result["drive_link"]
                                    c["resume_file_id"] = result["file_id"]

                                    add_log(f"Resume copied to your folder: {c['name']}")

                                except Exception as e:
                                    add_log(f"Could not copy resume for {c['name']}: {e}")

                        st.session_state.candidates = candidates
                        st.session_state.candidate_count = len(candidates)

                        add_log(
                            f"Loaded {len(candidates)} candidates. "
                            f"Resumes saved to your Drive folder."
                        )

                    except Exception as e:
                        add_log(f"Sheet error: {e}")
                        st.error(str(e))

                    st.rerun()

            # Show candidates
            candidates = st.session_state.candidates
            if candidates:
                st.markdown(f"**{len(candidates)} candidate(s) found**")

                if st.button("🤖 Run AI Screening", use_container_width=True):
                    set_node("resume_screening", "active")
                    add_log("AI screening started...")
                    from utils import call_llm
                    screened = []
                    for c in candidates:
                        resume_text = c.get("resume_text") or c.get("cover_note") or f"Candidate: {c['name']}, Experience: {c.get('experience','')}, Role: {c.get('current_role','')}"
                        try:
                            resp = call_llm(
                                system="You are an AI recruiter. Given a JD and resume, return ONLY JSON: {'score':int 0-100,'summary':str max 30 words,'strengths':list 2 str,'weaknesses':list 1 str}. No markdown.",
                                user=f"JD:\n{st.session_state.job_description}\n\nResume of {c['name']}:\n{resume_text}"
                            )
                            clean = resp.strip().strip("```json").strip("```").strip()
                            result = eval(clean)
                        except:
                            result = {"score":50,"summary":"Could not parse.","strengths":[],"weaknesses":[]}
                        c.update(result)
                        screened.append(c)
                        add_log(f"Screened {c['name']}: {result.get('score')}/100")

                    screened.sort(key=lambda x: x.get("score",0), reverse=True)
                    st.session_state.candidates  = screened
                    shortlisted = [c for c in screened if c.get("score",0) >= 60]
                    st.session_state.shortlisted = shortlisted
                    set_node("resume_screening", "done")
                    set_node("candidate_analysis", "done")
                    add_log(f"Screening done. Shortlisted: {len(shortlisted)}")

                    # Auto send rejection emails
                    from email_service import send_screening_rejection
                    for c in screened:
                        if c.get("score",0) < 60 and c.get("email"):
                            try:
                                send_screening_rejection(c["name"], c["email"], st.session_state.role_title)
                                add_log(f"Rejection email sent to {c['name']}")
                            except Exception as e:
                                add_log(f"Email error for {c['name']}: {e}")
                    st.rerun()

                # Display candidates
                for c in candidates:
                    score = c.get("score", None)
                    if score is not None:
                        color  = score_color(score)
                        status = "Shortlisted" if score >= 60 else "Rejected"
                        sc     = "#22c55e" if score >= 60 else "#ef4444"
                        st.markdown(f"""
                        <div class="node-card" style="border-color:{sc}">
                          <div style="display:flex;justify-content:space-between">
                            <span style="color:#f0f4ff;font-weight:600">👤 {c['name']}</span>
                            <span style="color:{sc};font-weight:700">{status} · {score}/100</span>
                          </div>
                          <p style="color:#9ca3af;font-size:12px;margin:4px 0">{c.get('email','')} · {c.get('phone','')} · Exp: {c.get('experience','')}</p>
                          <p style="color:#c9d1e0;font-size:13px">{c.get('summary','')}</p>
                          {"<a href='"+c.get('resume_link','')+"' target='_blank' style='color:#4f8ef7;font-size:12px'>📎 View Resume on Drive</a>" if c.get('resume_link') else ''}
                        </div>""", unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="node-card">
                          <span style="color:#f0f4ff;font-weight:600">👤 {c['name']}</span>
                          <p style="color:#9ca3af;font-size:12px;margin:4px 0">{c.get('email','')} · {c.get('phone','')} · Exp: {c.get('experience','')}</p>
                        </div>""", unsafe_allow_html=True)
            else:
                st.info("Click 'Load from Sheet' to fetch candidates from Google Form responses.")
    else:
        st.info("Post the JD first (Tab 2).")

# # ══════════════════════════════════════════════════════════════════════════════
# # TAB 4 — Interviews
# # ══════════════════════════════════════════════════════════════════════════════
# with tab4:
#     shortlisted = st.session_state.shortlisted

#     if shortlisted:
#         st.markdown("### 📅 Schedule Interviews")
#         st.info("Set date, time and duration for each shortlisted candidate, then send the Google Meet invite.")

#         for c in shortlisted:
#             name = c["name"]
#             email = c.get("email","")
#             st.markdown(f"#### 👤 {name}")

#             col_d2, col_t, col_dur = st.columns(3)
#             with col_d2:
#                 date_val = st.date_input(f"Date##{name}", value=datetime.date.today() + datetime.timedelta(days=1), key=f"date_{name}")
#             with col_t:
#                 time_val = st.time_input(f"Time##{name}", value=datetime.time(10,0), key=f"time_{name}")
#             with col_dur:
#                 dur_val = st.number_input(f"Duration (mins)##{name}", min_value=15, max_value=180, value=60, step=15, key=f"dur_{name}")

#             sent = st.session_state.invite_sent.get(name, False)
#             meet = st.session_state.meet_links.get(name, "")

#             if sent:
#                 st.success(f"✅ Invite sent · Meet: {meet}")
#             else:
#                 if st.button(f"📅 Send Calendar Invite to {name}", key=f"inv_{name}"):
#                     set_node("interview_scheduling","active")
#                     add_log(f"Creating calendar event for {name}...")
#                     try:
#                         from calendar_service import create_interview_event, parse_datetime
#                         from email_service import send_interview_invite
#                         dt = parse_datetime(str(date_val), str(time_val)[:5])
#                         result = create_interview_event(name, email, st.session_state.role_title, dt, dur_val)
#                         st.session_state.meet_links[name]  = result["meet_link"]
#                         st.session_state.invite_sent[name] = True
#                         slot_str = f"{date_val} {str(time_val)[:5]}"
#                         st.session_state.interview_slots[name] = slot_str

#                         # Also send email with meet link
#                         send_interview_invite(name, email, st.session_state.role_title, slot_str, result["meet_link"])
#                         set_node("interview_scheduling","done")
#                         add_log(f"Interview invite sent to {name} · {result['meet_link']}")
#                     except Exception as e:
#                         add_log(f"Calendar error: {e}")
#                         st.error(str(e))
#                     st.rerun()
#             st.markdown("---")

#         # ── Interview Feedback ───────────────────────────────────────────
#         if any(st.session_state.invite_sent.values()):
#             st.markdown("### 🎤 Interview Feedback (after interviews)")
#             for c in shortlisted:
#                 name = c["name"]
#                 if st.session_state.invite_sent.get(name):
#                     with st.expander(f"Submit Feedback — {name}"):
#                         tech  = st.slider("Technical Score",  0, 100, 70, key=f"tech_{name}")
#                         comm  = st.slider("Communication",    0, 100, 70, key=f"comm_{name}")
#                         notes = st.text_area("Interviewer Notes", key=f"notes_{name}", height=80)
#                         if st.button(f"Save Feedback — {name}", key=f"fb_{name}"):
#                             st.session_state.interview_results[name] = {
#                                 "technical_score":      tech,
#                                 "communication_score":  comm,
#                                 "notes":                notes,
#                                 "overall":              int((tech+comm)/2),
#                             }
#                             set_node("conduct_interview","done")
#                             add_log(f"Feedback saved for {name}: Tech={tech}, Comm={comm}")
#                             st.rerun()
#                     if name in st.session_state.interview_results:
#                         r = st.session_state.interview_results[name]
#                         st.success(f"Feedback saved · Tech: {r['technical_score']} · Comm: {r['communication_score']}")
#     else:
#         st.info("Complete AI screening first (Tab 3) to see shortlisted candidates here.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Interviews
# ══════════════════════════════════════════════════════════════════════════════
with tab4:

    shortlisted = st.session_state.shortlisted

    if shortlisted:

        st.markdown("### 📅 Schedule Interviews")
        st.info(
            "Set date, time and duration for each shortlisted candidate, "
            "then generate a Google Meet link. Copy the link and send it to "
            "the candidate manually."
        )

        for c in shortlisted:

            name  = c.get("name", "Unknown")
            email = (
                c.get("email", "").strip()
                or c.get("login_email", "").strip()
            )

            st.markdown(f"#### 👤 {name}")
            if email:
                st.caption(f"📧 {email}")

            col_d, col_t, col_dur = st.columns(3)

            with col_d:
                date_val = st.date_input(
                    f"Date##{name}",
                    value=datetime.date.today() + datetime.timedelta(days=1),
                    key=f"date_{name}",
                )

            with col_t:
                time_val = st.time_input(
                    f"Time##{name}",
                    value=datetime.time(10, 0),
                    key=f"time_{name}",
                )

            with col_dur:
                dur_val = st.number_input(
                    f"Duration (mins)##{name}",
                    min_value=15,
                    max_value=180,
                    value=60,
                    step=15,
                    key=f"dur_{name}",
                )

            # ── Generate Meet Link ─────────────────────────────────────────
            if st.session_state.invite_sent.get(name):
                meet = st.session_state.meet_links.get(name, "")
                st.success("✅ Meet link ready — copy and send to candidate:")
                st.code(meet, language="")
                st.markdown(f"[🔗 Open Meet]({meet})")

            else:
                if st.button(
                    f"🔗 Generate Meet Link — {name}",
                    key=f"inv_{name}",
                ):
                    set_node("interview_scheduling", "active")
                    add_log(f"Generating Meet link for {name}...")

                    try:
                        from calendar_service import (
                            create_interview_event,
                            parse_datetime,
                        )

                        dt = parse_datetime(str(date_val), str(time_val)[:5])

                        result = create_interview_event(
                            name,
                            "",                            # no email needed
                            st.session_state.role_title,
                            dt,
                            dur_val,
                        )

                        meet_link = result["meet_link"]
                        slot_str  = f"{date_val} {str(time_val)[:5]}"

                        st.session_state.meet_links[name]     = meet_link
                        st.session_state.invite_sent[name]    = True
                        st.session_state.interview_slots[name] = slot_str

                        set_node("interview_scheduling", "done")
                        add_log(f"Meet link generated for {name}: {meet_link}")

                    except Exception as e:
                        add_log(f"Calendar error for {name}: {e}")
                        st.error(str(e))

                    st.rerun()

            st.markdown("---")

        # ── Interview Feedback ─────────────────────────────────────────────
        if any(st.session_state.invite_sent.values()):

            st.markdown("### 🎤 Interview Feedback (after interviews)")

            for c in shortlisted:

                name = c.get("name", "Unknown")

                if not st.session_state.invite_sent.get(name):
                    continue

                with st.expander(f"Submit Feedback — {name}"):

                    tech = st.slider(
                        "Technical Score", 0, 100, 70,
                        key=f"tech_{name}",
                    )
                    comm = st.slider(
                        "Communication",   0, 100, 70,
                        key=f"comm_{name}",
                    )
                    notes = st.text_area(
                        "Interviewer Notes",
                        key=f"notes_{name}",
                        height=80,
                    )

                    if st.button(f"Save Feedback — {name}", key=f"fb_{name}"):
                        st.session_state.interview_results[name] = {
                            "technical_score": tech,
                            "communication_score": comm,
                            "notes": notes,
                            "overall": int((tech + comm) / 2),
                        }
                        set_node("conduct_interview", "done")
                        add_log(
                            f"Feedback saved for {name}: "
                            f"Tech={tech}, Comm={comm}"
                        )
                        st.rerun()

                if name in st.session_state.interview_results:
                    r = st.session_state.interview_results[name]
                    st.success(
                        f"✅ Feedback saved · "
                        f"Tech: {r['technical_score']} · "
                        f"Comm: {r['communication_score']} · "
                        f"Avg: {r['overall']}"
                    )

    else:
        st.info(
            "Complete AI screening first (Tab 3) "
            "to see shortlisted candidates here."
        )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — HR Decision
# ══════════════════════════════════════════════════════════════════════════════
with tab5:

    results = st.session_state.interview_results

    if results:

        st.markdown("### 👔 HR Final Decision")
        st.info(
            "Review interview feedback and decide: "
            "Approve (generate offer letter) or Reject (send regret email)."
        )

        for name, r in results.items():

            candidate = next(
                (c for c in st.session_state.shortlisted if c["name"] == name),
                {},
            )
            email = (
                candidate.get("email", "").strip()
                or candidate.get("login_email", "").strip()
            )

            # ── Candidate card ─────────────────────────────────────────────
            st.markdown(f"""
            <div class="node-card" style="margin-bottom:6px">
              <div style="display:flex;justify-content:space-between">
                <span style="color:#f0f4ff;font-weight:600;font-size:15px">
                  👤 {name}
                </span>
                <span style="color:#9ca3af;font-size:13px">
                  Tech: {r['technical_score']} ·
                  Comm: {r['communication_score']} ·
                  Avg: {r['overall']}
                </span>
              </div>
              <p style="color:#c9d1e0;font-size:13px;margin-top:4px">
                {r.get('notes', '')}
              </p>
            </div>""", unsafe_allow_html=True)

            decision = st.session_state.hr_decisions.get(name)

            if decision == "approved":
                st.success(f"✅ Offer letter sent to {name}")

            elif decision == "rejected":
                st.error(f"❌ Regret email sent to {name}")

            else:
                col_a, col_b = st.columns(2)

                # ── APPROVE ────────────────────────────────────────────────
                with col_a:
                    if st.button(
                        f"✅ Approve — {name}",
                        key=f"apr_{name}",
                    ):
                        set_node("hr_decision", "active")
                        add_log(f"HR approved {name}. Generating offer letter...")

                        try:
                            from utils import call_llm

                            offer_text = call_llm(
                                system=(
                                    "You are an HR manager. Write a professional "
                                    "offer letter. Include: warm greeting, role, "
                                    "salary range INR, joining date (2 weeks from "
                                    "today), benefits, and warm closing. Under 250 words."
                                ),
                                user=(
                                    f"Candidate: {name}\n"
                                    f"Role: {st.session_state.role_title}\n"
                                    f"Company: {os.getenv('COMPANY_NAME')}"
                                ),
                            )

                            from pdf_service import generate_offer_letter_pdf

                            pdf_path = generate_offer_letter_pdf(
                                name,
                                st.session_state.role_title,
                                offer_text,
                            )
                            add_log(f"Offer letter PDF generated: {pdf_path}")

                            from email_service import send_offer_letter

                            send_offer_letter(
                                name,
                                email,
                                st.session_state.role_title,
                                offer_text,
                                pdf_path,
                            )
                            add_log(f"Offer letter emailed to {name} ({email})")

                            st.session_state.hr_decisions[name] = "approved"
                            st.session_state.offer_sent[name]   = offer_text
                            st.session_state.hired               = name

                            set_node("hr_decision",  "done")
                            set_node("offer_letter", "done")
                            set_node("onboarding",   "done")

                        except Exception as e:
                            add_log(f"Offer error: {e}")
                            st.error(str(e))

                        st.rerun()

                # ── REJECT ─────────────────────────────────────────────────
                with col_b:
                    if st.button(
                        f"❌ Reject — {name}",
                        key=f"rej_{name}",
                    ):
                        set_node("hr_decision", "active")
                        add_log(f"HR rejected {name}. Sending regret email...")

                        try:
                            from email_service import send_regret_email

                            send_regret_email(
                                name,
                                email,
                                st.session_state.role_title,
                            )
                            add_log(f"Regret email sent to {name}")

                            st.session_state.hr_decisions[name] = "rejected"
                            st.session_state.regret_sent[name]  = True

                            set_node("hr_decision", "done")

                        except Exception as e:
                            add_log(f"Regret email error: {e}")
                            st.error(str(e))

                        st.rerun()

            st.markdown("---")

        # ── Offer Letter Preview ───────────────────────────────────────────
        for name, offer in st.session_state.offer_sent.items():
            with st.expander(f"📄 Offer Letter Preview — {name}"):
                st.text(offer)

    else:
        st.info(
            "Submit interview feedback in Tab 4 "
            "to make HR decisions here."
        )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 6 — Log
# ══════════════════════════════════════════════════════════════════════════════
with tab6:
    st.markdown("### 📋 Activity Log")
    logs = st.session_state.pipeline_log
    if logs:
        html = ""
        for entry in reversed(logs):
            parts = entry.split("] ",1)
            if len(parts)==2:
                html += f'<div class="log-line"><span>[{parts[0].lstrip("[")}</span>] {parts[1]}</div>'
            else:
                html += f'<div class="log-line">{entry}</div>'
        st.markdown(f'<div style="max-height:520px;overflow-y:auto;padding:10px;background:#1e2130;border-radius:10px;border:1px solid #2d2f3e">{html}</div>', unsafe_allow_html=True)
    else:
        st.info("Pipeline activity will appear here.")

    if st.button("🔃 Refresh Page"):
        st.rerun()