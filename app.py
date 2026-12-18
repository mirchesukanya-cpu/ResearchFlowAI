import io
import json
from google import genai
from google.genai import types
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from supabase import Client, create_client

st.set_page_config(
    page_title="ResearchFlow AI",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Executive Palette: Midnight Navy (#0F172A) + Teal (#0D9488) + Coral (#F97316) ---
st.markdown(
    """
<style>
    .stApp {
        background-color: #F4F6F9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }

    /* Dark Executive Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        border-right: 1px solid #334155;
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    .brand-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 24px;
        padding-top: 8px;
    }
    .brand-mark {
        width: 38px;
        height: 38px;
        border-radius: 10px;
        background: linear-gradient(135deg, #0D9488, #14B8A6);
        color: #FFFFFF !important;
        font-weight: 900;
        font-size: 19px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.35);
    }
    .brand-name {
        font-size: 20px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FFFFFF !important;
    }
    .brand-name span {
        color: #2DD4BF !important;
    }
    .nav-label {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.14em;
        color: #64748B !important;
        text-transform: uppercase;
        margin: 16px 0 8px 6px;
    }
    div[data-testid="stSidebar"] .stRadio > div {
        gap: 8px;
    }
    div[data-testid="stSidebar"] .stRadio label {
        padding: 10px 14px;
        border-radius: 10px;
        font-size: 15px;
        transition: all 0.18s ease;
        border: 1px solid transparent;
    }
    div[data-testid="stSidebar"] .stRadio label:hover {
        background-color: rgba(20, 184, 166, 0.14);
        border-color: rgba(45, 212, 191, 0.3);
    }
    .status-box {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 16px;
        margin-top: 22px;
    }
    .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #2DD4BF;
        margin-right: 6px;
        box-shadow: 0 0 8px #2DD4BF;
    }

    /* Typography */
    .crumb {
        font-size: 12px;
        font-weight: 700;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 6px;
    }
    .page-heading {
        font-size: 34px;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.025em;
        margin: 0;
        line-height: 1.2;
    }
    .page-desc {
        font-size: 16px;
        color: #475569;
        margin: 6px 0 26px 0;
    }
    .section-label {
        font-size: 20px;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.015em;
        margin: 28px 0 14px 0;
    }

    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(125deg, #0F172A 0%, #134E4A 58%, #0D9488 100%);
        border-radius: 22px;
        padding: 44px 42px;
        color: #FFFFFF;
        margin-bottom: 28px;
        box-shadow: 0 14px 34px rgba(15, 23, 42, 0.14);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 32px;
    }
    .hero-pill {
        display: inline-block;
        background: rgba(249, 115, 22, 0.24);
        border: 1px solid rgba(251, 146, 60, 0.5);
        color: #FED7AA;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        padding: 6px 14px;
        border-radius: 999px;
        margin-bottom: 16px;
    }
    .hero-headline {
        font-size: 38px;
        font-weight: 800;
        line-height: 1.15;
        letter-spacing: -0.025em;
        margin: 0 0 14px 0;
        color: #FFFFFF;
    }
    .hero-copy {
        font-size: 16px;
        color: #CBD5E1;
        max-width: 540px;
        line-height: 1.6;
        margin: 0;
    }
    .hero-stats-pill {
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.22);
        backdrop-filter: blur(8px);
        border-radius: 16px;
        padding: 24px 28px;
        min-width: 220px;
        text-align: center;
    }
    .hero-stats-num {
        font-size: 42px;
        font-weight: 800;
        color: #5EEAD4;
        line-height: 1;
    }
    .hero-stats-lbl {
        font-size: 13px;
        color: #E2E8F0;
        margin-top: 8px;
    }

    /* Pipeline Stepper */
    .pipeline-wrap {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 18px;
        padding: 28px 30px;
        margin: 12px 0 30px 0;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
    }
    .pipe-step {
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .pipe-node { text-align: center; flex: 1; }
    .pipe-circle {
        width: 48px; height: 48px; margin: 0 auto 10px auto;
        border-radius: 50%; font-weight: 800; font-size: 15px;
        display: flex; align-items: center; justify-content: center;
        border: 2px solid #CBD5E1; background: #F8FAFC; color: #475569;
    }
    .pipe-circle.active {
        background: #0D9488; border-color: #0D9488; color: #FFFFFF;
        box-shadow: 0 5px 14px rgba(13, 148, 136, 0.35);
    }
    .pipe-circle.accent {
        background: #F97316; border-color: #F97316; color: #FFFFFF;
        box-shadow: 0 5px 14px rgba(249, 115, 22, 0.3);
    }
    .pipe-title { font-size: 15px; font-weight: 700; color: #0F172A; }
    .pipe-sub { font-size: 12px; color: #64748B; margin-top: 3px; }
    .pipe-line {
        flex: 0.45; height: 3px;
        background: linear-gradient(90deg, #0D9488, #CBD5E1);
        border-radius: 2px; margin-bottom: 36px;
    }

    /* KPI Cards */
    .kpi-card {
        background: #FFFFFF; border: 1px solid #E2E8F0;
        border-left: 5px solid #0D9488; border-radius: 14px;
        padding: 20px 22px; box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        margin-bottom: 12px;
    }
    .kpi-card.coral { border-left-color: #F97316; }
    .kpi-card.navy  { border-left-color: #0F172A; }
    .kpi-card.sky   { border-left-color: #0284C7; }
    .kpi-lbl { font-size: 12px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.06em; }
    .kpi-val { font-size: 32px; font-weight: 800; color: #0F172A; margin-top: 6px; line-height: 1.1; }
    .kpi-note { font-size: 13px; color: #0D9488; margin-top: 4px; font-weight: 600; }

    /* Stage Cards */
    .stage-card {
        background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 16px;
        padding: 26px 26px 22px 26px; min-height: 165px;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04); margin-bottom: 12px;
    }
    .stage-tag {
        display: inline-block; font-size: 11px; font-weight: 800;
        color: #0D9488; background: #CCFBF1; padding: 4px 10px;
        border-radius: 999px; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 12px;
    }
    .stage-tag.coral { color: #C2410C; background: #FFEDD5; }
    .stage-tag.navy  { color: #0F172A; background: #E2E8F0; }
    .stage-tag.sky   { color: #0369A1; background: #E0F2FE; }
    .stage-name { font-size: 20px; font-weight: 800; color: #0F172A; margin-bottom: 8px; }
    .stage-text { font-size: 14px; color: #475569; line-height: 1.55; }

    /* Public Multi-Page Survey Card */
    .survey-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 5px solid #0D9488;
        border-radius: 18px;
        padding: 36px 38px;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
        margin: 18px 0 22px 0;
    }
    .survey-step-badge {
        display: inline-block;
        background: #CCFBF1;
        color: #0F766E;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 14px;
    }
    .survey-q-title {
        font-size: 22px;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.35;
        margin-bottom: 16px;
    }

    /* Buttons */
    div.stButton > button {
        background-color: #0D9488; color: #FFFFFF; border: none;
        border-radius: 10px; padding: 10px 20px; font-weight: 700; font-size: 14px;
    }
    div.stButton > button:hover {
        background-color: #0F766E; color: #FFFFFF;
    }
    div.stDownloadButton > button {
        background-color: #0F172A; color: #FFFFFF; border: none;
        border-radius: 10px; font-weight: 700; font-size: 14px;
    }
</style>
""",
    unsafe_allow_html=True,
)


# --- Supabase Client ---
_sb_url = st.secrets["SUPABASE_URL"].strip()
_sb_key = st.secrets["SUPABASE_KEY"].strip()
supabase: Client = create_client(_sb_url, _sb_key)

PLAN_LIMITS = {
    "free": {
        "max_projects": 1,
        "max_responses": 50,
        "label": "Free Trial (₹0/mo)",
    },
    "pro": {
        "max_projects": 5,
        "max_responses": 1000,
        "label": "Pro (₹999/mo)",
    },
    "agency": {
        "max_projects": 999,
        "max_responses": 999999,
        "label": "Agency (₹2,499/mo)",
    },
}

DEFAULT_QUESTIONS = [
    {
        "id": "Q1",
        "text": (
            "How often do you typically purchase clothing or fashion"
            " accessories online?"
        ),
        "type": "radio",
        "options": [
            "Multiple times a week",
            "2-3 times a month",
            "Once a month",
            "Once every 2-3 months",
        ],
        "skip_logic": None,
    },
    {
        "id": "Q2",
        "text": (
            "In the past 3 months, have you ever added items to your cart on"
            " UrbanStyle but left the site without placing the order?"
        ),
        "type": "radio",
        "options": ["Yes", "No", "I have not visited UrbanStyle"],
        "skip_logic": None,
    },
    {
        "id": "Q3",
        "text": (
            "What were the primary reasons you did not complete your purchase"
            " on UrbanStyle? (Select up to 3)"
        ),
        "type": "multiselect",
        "options": [
            "Unexpected delivery or shipping charges at checkout",
            "Uncertainty about sizing, fit, or fabric quality",
            "Estimated delivery time was too long",
            "Prices were too high compared to platforms like Myntra or Ajio",
            "Preferred payment method was unavailable or payment failed",
            "Strict or unclear return/exchange policy",
            "Just browsing or saving items for later",
        ],
        "skip_logic": {"if": "Q2", "equals": "Yes"},
    },
    {
        "id": "Q4",
        "text": (
            "Compared to other online fashion retailers (such as Myntra or"
            " Ajio), how would you rate UrbanStyle on overall value and"
            " convenience?"
        ),
        "type": "radio",
        "options": [
            "Much better",
            "Somewhat better",
            "About the same",
            "Somewhat worse",
            "Much worse",
            "Never shopped at competitors",
        ],
        "skip_logic": None,
    },
    {
        "id": "Q5",
        "text": (
            "Which of the following incentives would most effectively encourage"
            " you to complete an order left in your shopping cart?"
        ),
        "type": "radio",
        "options": [
            "Free shipping with no minimum spend requirement",
            "An exclusive instant discount code (e.g., 10-15% off cart)",
            "Guaranteed express/next-day delivery",
            "A 'Try and Buy' option or doorstep sizing exchange",
            "Real customer photos and detailed fit feedback on product pages",
        ],
        "skip_logic": None,
    },
]

CHART_PALETTE = [
    "#0D9488",
    "#0F172A",
    "#F97316",
    "#0284C7",
    "#6366F1",
    "#14B8A6",
    "#FB923C",
]


# --- Supabase Helper Functions ---
def get_user_profile(user_id):
  res = supabase.table("profiles").select("*").eq("id", user_id).execute()
  return (
      res.data[0]
      if res.data
      else {"plan": "free", "full_name": "User", "company": ""}
  )


def get_or_create_survey(project_id):
  res = (
      supabase.table("surveys")
      .select("*")
      .eq("project_id", project_id)
      .execute()
  )
  if res.data:
    return res.data[0]
  created = (
      supabase.table("surveys")
      .insert({
          "project_id": project_id,
          "questions_json": DEFAULT_QUESTIONS,
          "target_quota": 100,
      })
      .execute()
      .data[0]
  )
  return created


def load_survey_by_id(sid):
  try:
    res = supabase.table("surveys").select("*").eq("id", sid).execute()
    if res.data:
      return res.data[0]
  except Exception:
    pass
  return None


def save_survey_questions(sid, questions_list):
  supabase.table("surveys").update({
      "questions_json": questions_list,
  }).eq("id", sid).execute()


def save_survey_quota(sid, quota_val):
  supabase.table("surveys").update({
      "target_quota": int(quota_val),
  }).eq("id", sid).execute()


def load_responses_df(sid):
  try:
    res = (
        supabase.table("responses")
        .select("answers_json, submitted_at")
        .eq("survey_id", sid)
        .execute()
    )
    if res.data:
      rows = [r["answers_json"] for r in res.data if r.get("answers_json")]
      return pd.DataFrame(rows)
  except Exception:
    pass
  return pd.DataFrame()


def call_gemini_json(prompt):
  client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
  response = client.models.generate_content(
      model="gemini-3.8-flash",
      contents=prompt,
      config=types.GenerateContentConfig(
          response_mime_type="application/json",
          temperature=0.3,
      ),
  )
  return json.loads(response.text)


def call_gemini_text(prompt):
  client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
  response = client.models.generate_content(
      model="gemini-3.8-flash",
      contents=prompt,
      config=types.GenerateContentConfig(temperature=0.4),
  )
  return response.text


def render_back_nav(items):
  cols = st.columns(len(items) + 1)
  for idx, (label, target) in enumerate(items):
    with cols[idx]:
      if st.button(
          label, key=f"back_{target}_{idx}", use_container_width=True
      ):
        st.session_state.nav_page = target
        st.rerun()
  st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# --- ONE-QUESTION-PER-PAGE SURVEY WITH CONTINUE & BACK BUTTONS ---
def render_multipage_survey(questions, sid, is_preview=False):
  if not questions:
    st.info("No questions configured for this survey yet.")
    return

  state_prefix = f"srv_{'prev' if is_preview else 'pub'}_{sid}"
  idx_key = f"{state_prefix}_idx"
  ans_key = f"{state_prefix}_ans"
  done_key = f"{state_prefix}_done"

  if idx_key not in st.session_state:
    st.session_state[idx_key] = 0
  if ans_key not in st.session_state:
    st.session_state[ans_key] = {}
  if done_key not in st.session_state:
    st.session_state[done_key] = False

  def should_skip(q_obj, answers_dict):
    skip = q_obj.get("skip_logic")
    if isinstance(skip, dict) and "if" in skip and "equals" in skip:
      return answers_dict.get(skip["if"]) != skip["equals"]
    return False

  if st.session_state[done_key]:
    st.markdown(
        """
        <div class="survey-card" style="text-align:center;">
            <div class="survey-step-badge">Completed</div>
            <div class="survey-q-title">🎉 Thank you for your response!</div>
            <p style="color:#475569;">Your answers have been recorded securely.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Start Another Response", key=f"{state_prefix}_restart"):
      st.session_state[idx_key] = 0
      st.session_state[ans_key] = {}
      st.session_state[done_key] = False
      st.rerun()
    return

  total_q = len(questions)
  cur_idx = st.session_state[idx_key]
  cur_idx = max(0, min(cur_idx, total_q - 1))
  q = questions[cur_idx]

  q_id = str(q.get("id", f"Q{cur_idx + 1}"))
  q_text = q.get("text", q_id)
  q_type = str(q.get("type", "text")).lower()
  options = q.get("options") or []

  # Progress Bar
  st.progress((cur_idx + 1) / total_q)
  st.caption(f"Question **{cur_idx + 1}** of **{total_q}**")

  st.markdown(
      f"""
      <div class="survey-card">
          <div class="survey-step-badge">{q_id}</div>
          <div class="survey-q-title">{q_text}</div>
      </div>
      """,
      unsafe_allow_html=True,
  )

  existing_val = st.session_state[ans_key].get(q_id)
  widget_key = f"{state_prefix}_w_{q_id}_{cur_idx}"

  if q_type in ["radio", "single_choice", "single"] and options:
    default_i = (
        options.index(existing_val) if existing_val in options else 0
    )
    current_val = st.radio(
        "Select one:",
        options,
        index=default_i,
        key=widget_key,
        label_visibility="collapsed",
    )
  elif q_type in ["selectbox", "dropdown"] and options:
    default_i = (
        options.index(existing_val) if existing_val in options else 0
    )
    current_val = st.selectbox(
        "Select one:",
        options,
        index=default_i,
        key=widget_key,
        label_visibility="collapsed",
    )
  elif q_type in ["multiselect", "multiple_choice", "multi"] and options:
    default_list = (
        [x.strip() for x in existing_val.split(",") if x.strip() in options]
        if isinstance(existing_val, str) and existing_val
        else []
    )
    selected = st.multiselect(
        "Select one or more:",
        options,
        default=default_list,
        key=widget_key,
        label_visibility="collapsed",
    )
    current_val = ", ".join(selected)
  else:
    current_val = st.text_input(
        "Your answer:",
        value=existing_val if isinstance(existing_val, str) else "",
        key=widget_key,
        label_visibility="collapsed",
    )

  # Find previous / next non-skipped question index
  def find_next_idx(from_i, temp_ans):
    ni = from_i + 1
    while ni < total_q and should_skip(questions[ni], temp_ans):
      skip_qid = str(questions[ni].get("id", f"Q{ni + 1}"))
      temp_ans[skip_qid] = "Not applicable"
      ni += 1
    return ni

  def find_prev_idx(from_i, temp_ans):
    pi = from_i - 1
    while pi >= 0 and should_skip(questions[pi], temp_ans):
      pi -= 1
    return max(0, pi)

  st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
  nav_l, _, nav_r = st.columns([1.2, 2, 1.4])

  with nav_l:
    if cur_idx > 0:
      if st.button(
          "← Back", key=f"{state_prefix}_back_{cur_idx}", use_container_width=True
      ):
        st.session_state[ans_key][q_id] = current_val
        st.session_state[idx_key] = find_prev_idx(
            cur_idx, st.session_state[ans_key]
        )
        st.rerun()

  with nav_r:
    temp_answers = dict(st.session_state[ans_key])
    temp_answers[q_id] = current_val
    next_idx = find_next_idx(cur_idx, temp_answers)

    if next_idx < total_q:
      if st.button(
          "Continue →",
          key=f"{state_prefix}_next_{cur_idx}",
          use_container_width=True,
      ):
        st.session_state[ans_key] = temp_answers
        st.session_state[idx_key] = next_idx
        st.rerun()
    else:
      if st.button(
          "Submit Survey ✓",
          key=f"{state_prefix}_submit_{cur_idx}",
          use_container_width=True,
      ):
        if is_preview:
          st.success(
              "Preview completed! (Preview answers are not saved to your"
              " live response count.)"
          )
          st.session_state[done_key] = True
          st.rerun()
        else:
          try:
            supabase.table("responses").insert({
                "survey_id": sid,
                "answers_json": temp_answers,
            }).execute()
            st.session_state[done_key] = True
            st.rerun()
          except Exception as e:
            st.error(f"Could not save response: {e}")


# =========================================================
# ROUTING: PUBLIC SURVEY LINK (?survey_id=<uuid>)
# =========================================================
public_survey_id = st.query_params.get("survey_id")
if public_survey_id:
  _, center_col, _ = st.columns([0.6, 2.8, 0.6])
  with center_col:
    st.markdown(
        '<div class="brand-row" style="justify-content:center; margin-bottom:6px;">'
        '<div class="brand-mark">◈</div>'
        '<div class="brand-name" style="color:#0F172A !important;">ResearchFlow <span style="color:#0D9488 !important;">AI</span></div>'
        "</div>",
        unsafe_allow_html=True,
    )
    survey_rec = load_survey_by_id(public_survey_id)
    if not survey_rec:
      st.error("This survey link is invalid or has been removed.")
    else:
      render_multipage_survey(
          survey_rec.get("questions_json") or DEFAULT_QUESTIONS,
          public_survey_id,
          is_preview=False,
      )
  st.stop()


# =========================================================
# SAAS AUTH SCREEN (Sign In / Sign Up)
# =========================================================
if "user" not in st.session_state:
  st.session_state.user = None

if st.session_state.user is None:
  st.markdown(
      """
      <div class="hero-banner" style="max-width:580px; margin: 36px auto 22px auto; flex-direction:column; text-align:center;">
          <div class="hero-pill">All-in-One Market Research SaaS</div>
          <div class="hero-headline" style="font-size:34px;">ResearchFlow AI</div>
          <p class="hero-copy">Sign up or log in to create multiple research projects, launch multi-page surveys, and generate executive reports.</p>
      </div>
      """,
      unsafe_allow_html=True,
  )
  _, mid, _ = st.columns([1, 1.4, 1])
  with mid:
    tab_in, tab_up = st.tabs(["Sign In", "Create Account"])
    with tab_in:
      email = st.text_input("Work Email", key="in_email")
      pwd = st.text_input("Password", type="password", key="in_pwd")
      if st.button("Sign In →", use_container_width=True):
        try:
          res = supabase.auth.sign_in_with_password(
              {"email": email, "password": pwd}
          )
          st.session_state.user = res.user
          st.rerun()
        except Exception as e:
          st.error(f"Login failed: {e}")

    with tab_up:
      full_name = st.text_input("Full Name", key="up_name")
      company = st.text_input("Company / Brand Name", key="up_company")
      email_up = st.text_input("Work Email", key="up_email")
      pwd_up = st.text_input(
          "Password (min 6 chars)", type="password", key="up_pwd"
      )
      if st.button("Start Free Trial →", use_container_width=True):
        try:
          res = supabase.auth.sign_up({"email": email_up, "password": pwd_up})
          if res.user:
            supabase.table("profiles").upsert({
                "id": res.user.id,
                "email": email_up,
                "full_name": full_name,
                "company": company,
                "plan": "free",
            }).execute()
            st.session_state.user = res.user
            st.success("Account created! Welcome to ResearchFlow AI.")
            st.rerun()
        except Exception as e:
          st.error(f"Sign up failed: {e}")
  st.stop()


# =========================================================
# LOGGED-IN SAAS WORKSPACE
# =========================================================
user_id = st.session_state.user.id
profile = get_user_profile(user_id)
plan = profile.get("plan", "free")
limits = PLAN_LIMITS.get(plan, PLAN_LIMITS["free"])

# Load user's projects
proj_res = (
    supabase.table("projects")
    .select("*")
    .eq("user_id", user_id)
    .order("created_at", desc=True)
    .execute()
)
user_projects = proj_res.data or []

if "active_project_id" not in st.session_state and user_projects:
  st.session_state.active_project_id = user_projects[0]["id"]

active_project = next(
    (p for p in user_projects if p["id"] == st.session_state.get("active_project_id")),
    None,
)

nav_options = [
    "My Projects",
    "Overview",
    "AI Brief Studio",
    "Survey & Link",
    "Data Analytics",
    "Executive Reports",
    "Settings",
]
if "nav_page" not in st.session_state:
  st.session_state.nav_page = "Overview" if active_project else "My Projects"

with st.sidebar:
  st.markdown(
      """
      <div class="brand-row">
          <div class="brand-mark">◈</div>
          <div class="brand-name">ResearchFlow <span>AI</span></div>
      </div>
      <div class="nav-label">Command Center</div>
      """,
      unsafe_allow_html=True,
  )
  selected_page = st.radio(
      "Navigation",
      nav_options,
      index=nav_options.index(st.session_state.nav_page),
      label_visibility="collapsed",
  )
  st.session_state.nav_page = selected_page

  proj_label = active_project["name"] if active_project else "None selected"
  st.markdown(
      f"""
      <div class="status-box">
          <div style="font-size:13px; font-weight:700; color:#FFFFFF; margin-bottom:6px;">
              <span class="status-dot"></span>{limits['label']}
          </div>
          <div style="font-size:12px; color:#94A3B8; line-height:1.55;">
              User: <b style="color:#E2E8F0;">{profile.get('full_name') or 'User'}</b><br>
              Active Project: <b style="color:#5EEAD4;">{proj_label}</b>
          </div>
      </div>
      """,
      unsafe_allow_html=True,
  )
  st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
  if st.button("Sign Out", use_container_width=True):
    try:
      supabase.auth.sign_out()
    except Exception:
      pass
    st.session_state.clear()
    st.rerun()

# Top Bar
t_left, t_right = st.columns([4, 1])
with t_left:
  st.markdown(
      f'<div class="crumb">Workspace / {selected_page}</div>',
      unsafe_allow_html=True,
  )
with t_right:
  if st.button("+ New Project"):
    st.session_state.nav_page = "My Projects"
    st.rerun()


# =========================================================
# PAGE 6: SETTINGS
# =========================================================
if selected_page == "Settings":
  st.markdown(
      '<div class="page-heading">Settings</div>'
      '<div class="page-desc">Manage your account profile, security, billing,'
      ' and active project.</div>',
      unsafe_allow_html=True,
  )

  tab_prof, tab_sec, tab_bill, tab_proj = st.tabs(
      ["👤 Profile", "🔐 Security", "💳 Plan & Billing", "⚙️ Project"]
  )

  with tab_prof:
    new_name = st.text_input("Full Name", value=profile.get("full_name") or "")
    new_company = st.text_input(
        "Company / Brand Name", value=profile.get("company") or ""
    )
    if st.button("Save Profile"):
      try:
        supabase.table("profiles").update({
            "full_name": new_name.strip(),
            "company": new_company.strip(),
        }).eq("id", user_id).execute()
        st.success("Profile updated!")
        st.rerun()
      except Exception as e:
        st.error(f"Could not update profile: {e}")

  with tab_sec:
    st.caption(
        f"Logged in as **{profile.get('email') or st.session_state.user.email}**"
    )
    new_pwd = st.text_input("New Password (min 6 chars)", type="password")
    confirm_pwd = st.text_input("Confirm New Password", type="password")
    if st.button("Update Password"):
      if len(new_pwd) < 6:
        st.warning("Password must be at least 6 characters.")
      elif new_pwd != confirm_pwd:
        st.warning("Passwords do not match.")
      else:
        try:
          supabase.auth.update_user({"password": new_pwd})
          st.success("Password updated successfully!")
        except Exception as e:
          st.error(f"Could not update password: {e}")

  with tab_bill:
    st.markdown(f"**Current Plan:** {limits['label']}")
    st.write(
        f"• Projects used: **{len(user_projects)} / {limits['max_projects']}**"
    )
    st.write(f"• Max responses per survey: **{limits['max_responses']}**")
    st.link_button("Upgrade Plan (Razorpay)", "https://razorpay.com")

  with tab_proj:
    if active_project:
      edit_pname = st.text_input("Project Name", value=active_project["name"])
      edit_pdesc = st.text_input(
          "Description", value=active_project.get("description") or ""
      )
      col_s, col_d = st.columns(2)
      with col_s:
        if st.button("Save Project Details"):
          supabase.table("projects").update({
              "name": edit_pname.strip(),
              "description": edit_pdesc.strip(),
          }).eq("id", active_project["id"]).execute()
          st.success("Project updated!")
          st.rerun()
      with col_d:
        if st.button("🗑️ Delete Active Project"):
          supabase.table("projects").delete().eq(
              "id", active_project["id"]
          ).execute()
          st.session_state.pop("active_project_id", None)
          st.session_state.nav_page = "My Projects"
          st.success("Project deleted.")
          st.rerun()
    else:
      st.info("No active project selected.")
  st.stop()


# =========================================================
# PAGE 0: MY PROJECTS HUB
# =========================================================
if selected_page == "My Projects" or active_project is None:
  st.markdown('<div class="page-heading">My Projects</div>', unsafe_allow_html=True)
  st.markdown(
      f'<div class="page-desc">Plan: <b>{limits["label"]}</b> • Logged in as <b>{profile.get("full_name") or "User"}</b> ({len(user_projects)}/{limits["max_projects"]} projects used)</div>',
      unsafe_allow_html=True,
  )

  with st.expander("➕ Create New Project", expanded=(len(user_projects) == 0)):
    if len(user_projects) >= limits["max_projects"]:
      st.warning(
          f"You reached the **{limits['max_projects']}-project limit** on the"
          f" **{limits['label']}** plan. Upgrade to Pro or Agency to unlock"
          " more projects."
      )
      st.link_button("Upgrade Plan (Razorpay)", "https://razorpay.com")
    else:
      p_name = st.text_input("Project Name (e.g., UrbanStyle Cart Study)")
      p_desc = st.text_input("Short Objective (optional)")
      if st.button("Create Project"):
        if p_name.strip():
          proj = (
              supabase.table("projects")
              .insert({
                  "user_id": user_id,
                  "name": p_name.strip(),
                  "description": p_desc.strip(),
              })
              .execute()
              .data[0]
          )
          supabase.table("surveys").insert({
              "project_id": proj["id"],
              "questions_json": DEFAULT_QUESTIONS,
              "target_quota": limits["max_responses"],
          }).execute()
          st.session_state.active_project_id = proj["id"]
          st.session_state.nav_page = "Overview"
          st.success(f"Created **{p_name}**!")
          st.rerun()

  for p in user_projects:
    with st.container(border=True):
      c1, c2 = st.columns([4, 1])
      c1.markdown(
          f"**{p['name']}**  \n<span style='color:#64748B;font-size:13px'>{p.get('description') or 'Market research project'}</span>",
          unsafe_allow_html=True,
      )
      if c2.button("Open →", key=f"open_{p['id']}", use_container_width=True):
        st.session_state.active_project_id = p["id"]
        st.session_state.nav_page = "Overview"
        st.rerun()
  st.stop()


# Load active project's survey & responses
active_survey = get_or_create_survey(active_project["id"])
survey_id = active_survey["id"]
active_questions = active_survey.get("questions_json") or DEFAULT_QUESTIONS
df = load_responses_df(survey_id)

total_n = len(df) if not df.empty else 0
q_count = len(active_questions)
cols = list(df.columns) if not df.empty else []
completeness = (
    round((df[cols].notna().sum().sum() / (total_n * len(cols))) * 100, 1)
    if total_n > 0 and len(cols) > 0
    else 0
)


# =========================================================
# PAGE 1: OVERVIEW
# =========================================================
if selected_page == "Overview":
  st.markdown(
      f"""
      <div class="hero-banner">
          <div>
              <div class="hero-pill">{active_project['name']}</div>
              <div class="hero-headline">Turn raw responses into<br>executive decisions.</div>
              <p class="hero-copy">
                  Design AI-powered surveys, distribute one-question-per-page links,
                  and transform findings into visual dashboards and board-ready reports.
              </p>
          </div>
          <div class="hero-stats-pill">
              <div class="hero-stats-num">{total_n}</div>
              <div class="hero-stats-lbl">Total Responses Collected</div>
          </div>
      </div>
      """,
      unsafe_allow_html=True,
  )

  st.markdown(
      f"""
      <div class="pipeline-wrap">
          <div style="font-size:13px; font-weight:800; color:#0F172A; margin-bottom:20px; text-transform:uppercase; letter-spacing:0.08em;">
              Research-to-Insight Pipeline
          </div>
          <div class="pipe-step">
              <div class="pipe-node">
                  <div class="pipe-circle active">01</div>
                  <div class="pipe-title">Brief</div>
                  <div class="pipe-sub">AI Questionnaire</div>
              </div>
              <div class="pipe-line"></div>
              <div class="pipe-node">
                  <div class="pipe-circle active">02</div>
                  <div class="pipe-title">Collect</div>
                  <div class="pipe-sub">{q_count} live questions</div>
              </div>
              <div class="pipe-line"></div>
              <div class="pipe-node">
                  <div class="pipe-circle {'active' if total_n > 0 else ''}">03</div>
                  <div class="pipe-title">Analyze</div>
                  <div class="pipe-sub">{total_n} responses</div>
              </div>
              <div class="pipe-line"></div>
              <div class="pipe-node">
                  <div class="pipe-circle {'accent' if total_n > 0 else ''}">04</div>
                  <div class="pipe-title">Report</div>
                  <div class="pipe-sub">AI & Excel Export</div>
              </div>
          </div>
      </div>
      """,
      unsafe_allow_html=True,
  )

  k1, k2, k3, k4 = st.columns(4, gap="large")
  k1.markdown(
      f'<div class="kpi-card"><div class="kpi-lbl">Responses</div><div class="kpi-val">{total_n}</div><div class="kpi-note">Supabase Live Sync</div></div>',
      unsafe_allow_html=True,
  )
  k2.markdown(
      f'<div class="kpi-card coral"><div class="kpi-lbl">Data Quality</div><div class="kpi-val">{completeness}%</div><div class="kpi-note">Completeness Score</div></div>',
      unsafe_allow_html=True,
  )
  k3.markdown(
      f'<div class="kpi-card navy"><div class="kpi-lbl">Questions</div><div class="kpi-val">{q_count}</div><div class="kpi-note">1-per-Page Flow</div></div>',
      unsafe_allow_html=True,
  )
  k4.markdown(
      f'<div class="kpi-card sky"><div class="kpi-lbl">Quota Target</div><div class="kpi-val">{active_survey.get("target_quota", 100)}</div><div class="kpi-note">Public Link Ready</div></div>',
      unsafe_allow_html=True,
  )

  st.markdown(
      '<div class="section-label">Explore Your Workspace</div>',
      unsafe_allow_html=True,
  )

  r1_a, r1_b = st.columns(2, gap="large")
  with r1_a:
    st.markdown(
        '<div class="stage-card"><div class="stage-tag">Stage 01</div><div class="stage-name">AI Brief Studio</div><div class="stage-text">Generate structured surveys with Gemini from any research brief, or load the UrbanStyle template instantly.</div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Open Brief Studio →", key="qa_1", use_container_width=True):
      st.session_state.nav_page = "AI Brief Studio"
      st.rerun()

  with r1_b:
    st.markdown(
        '<div class="stage-card"><div class="stage-tag sky">Stage 02</div><div class="stage-name">Survey & Link</div><div class="stage-text">Preview your step-by-step survey (Continue/Back buttons), set quotas, and copy your public share URL.</div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Open Survey Link →", key="qa_2", use_container_width=True):
      st.session_state.nav_page = "Survey & Link"
      st.rerun()

  st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

  r2_a, r2_b = st.columns(2, gap="large")
  with r2_a:
    st.markdown(
        '<div class="stage-card"><div class="stage-tag navy">Stage 03</div><div class="stage-name">Data Analytics</div><div class="stage-text">Explore charts, cross-tabs, Opportunity Score (OS) calculations, and respondent clusters.</div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Open Data Analytics →", key="qa_3", use_container_width=True):
      st.session_state.nav_page = "Data Analytics"
      st.rerun()

  with r2_b:
    st.markdown(
        '<div class="stage-card"><div class="stage-tag coral">Stage 04</div><div class="stage-name">Executive Reports</div><div class="stage-text">View instant TLDR takeaways, statistical summaries, AI executive insights, and Excel reports.</div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Open Reports →", key="qa_4", use_container_width=True):
      st.session_state.nav_page = "Executive Reports"
      st.rerun()

  st.markdown(
      '<div class="section-label">System & Data Readiness</div>',
      unsafe_allow_html=True,
  )
  fig_gauge = go.Figure(
      go.Indicator(
          mode="gauge+number",
          value=completeness if total_n > 0 else 100,
          number={"suffix": "%", "font": {"color": "#0F172A", "size": 46}},
          title={
              "text": (
                  "Response Completeness"
                  if total_n > 0
                  else "System Readiness"
              ),
              "font": {"size": 16, "color": "#475569"},
          },
          gauge={
              "axis": {"range": [0, 100], "tickcolor": "#CBD5E1"},
              "bar": {"color": "#0D9488"},
              "bgcolor": "#F1F5F9",
              "steps": [
                  {"range": [0, 50], "color": "#FFE4E6"},
                  {"range": [50, 80], "color": "#FEF3C7"},
                  {"range": [80, 100], "color": "#CCFBF1"},
              ],
          },
      )
  )
  fig_gauge.update_layout(
      height=270, margin=dict(l=30, r=30, t=40, b=10), paper_bgcolor="white"
  )
  st.plotly_chart(fig_gauge, use_container_width=True)


# =========================================================
# PAGE 2: AI BRIEF STUDIO
# =========================================================
elif selected_page == "AI Brief Studio":
  render_back_nav([("← Overview", "Overview")])
  st.markdown(
      '<div class="page-heading">AI Questionnaire Generator</div>'
      '<div class="page-desc">Transform any research brief into structured JSON questions with skip logic.</div>',
      unsafe_allow_html=True,
  )

  brief = st.text_area(
      "Research problem, objectives, and target audience:",
      placeholder=(
          "Example: Understand online cart abandonment, sizing concerns, and"
          " shipping incentives among UrbanStyle shoppers."
      ),
      height=140,
  )

  btn1, btn2 = st.columns([1, 1])
  with btn1:
    gen_clicked = st.button("Generate Questionnaire")
  with btn2:
    if st.button("⚡ Load UrbanStyle Template (Instant)"):
      st.session_state.generated_questions = DEFAULT_QUESTIONS
      st.success("UrbanStyle template loaded! Click Launch below.")

  if gen_clicked:
    if not brief.strip():
      st.warning("Please enter a research brief first.")
    elif "GEMINI_API_KEY" not in st.secrets:
      st.error("Please add GEMINI_API_KEY in Streamlit Secrets.")
    else:
      with st.spinner("Generating questions..."):
        try:
          prompt = f"""
          You are an experienced market research specialist.
          Based on this research brief, generate 5 clear, unbiased survey questions with options and suggested skip logic.
          Return a JSON array of objects with keys: id, text, type, options, skip_logic.
          For 'type', use one of: "radio", "selectbox", "multiselect", or "text".
          For 'skip_logic', use either null or an object like {{"if": "Q1", "equals": "Yes"}}.

          Research Brief:
          {brief}
          """
          st.session_state.generated_questions = call_gemini_json(prompt)
          st.success("Questionnaire generated!")
        except Exception as e:
          st.error(
              f"API busy/error: {e}. You can click 'Load UrbanStyle Template"
              " (Instant)' to continue."
          )

  if "generated_questions" in st.session_state:
    gq = st.session_state.generated_questions
    st.json(gq)
    col_a, col_b = st.columns(2)
    with col_a:
      if st.button("🚀 Launch This Survey Live"):
        save_survey_questions(survey_id, gq)
        st.success(f"**{active_project['name']}** is now LIVE for everyone!")
        st.rerun()
    with col_b:
      st.download_button(
          "Download Questionnaire JSON",
          data=json.dumps(gq, indent=2),
          file_name="questionnaire.json",
          mime="application/json",
      )


# =========================================================
# PAGE 3: SURVEY & LINK (+ QUOTAS + MULTI-PAGE PREVIEW)
# =========================================================
elif selected_page == "Survey & Link":
  render_back_nav([
      ("← Overview", "Overview"),
      ("← 1. Brief Studio", "AI Brief Studio"),
  ])
  st.markdown(
      f'<div class="page-heading">Survey Preview & Public Link</div>'
      f'<div class="page-desc">Share this link for <b>{active_project["name"]}</b> — each question opens on its own page with Continue & Back buttons.</div>',
      unsafe_allow_html=True,
  )

  public_url = f"https://researchflowai-f8pqbsuj748jmxqkzyzpk6.streamlit.app/?survey_id={survey_id}"
  st.code(public_url, language="text")

  with st.expander("Upload a Saved Questionnaire (JSON)"):
    uploaded_file = st.file_uploader("Upload questionnaire.json", type=["json"])
    if uploaded_file is not None:
      try:
        loaded_q = json.load(uploaded_file)
        if isinstance(loaded_q, list) and len(loaded_q) > 0:
          if st.button("Save Uploaded Survey Live"):
            save_survey_questions(survey_id, loaded_q)
            st.success(f"Saved {len(loaded_q)} questions live!")
            st.rerun()
      except Exception as e:
        st.error(f"Invalid JSON file: {e}")

  st.divider()
  st.subheader("🎯 Survey Quotas")
  q_c1, q_c2 = st.columns([2, 1])
  current_quota = int(active_survey.get("target_quota", 100))
  new_quota = q_c1.number_input(
      "Target Total Responses:", min_value=1, value=current_quota, step=10
  )
  with q_c2:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    if st.button("Save Quota"):
      save_survey_quota(survey_id, new_quota)
      st.success("Quota updated!")
      st.rerun()

  pct_done = min(total_n / new_quota, 1.0)
  st.progress(pct_done)
  st.caption(
      f"**{total_n} / {new_quota}** responses collected"
      f" ({round(pct_done * 100, 1)}%)"
  )
  if total_n >= new_quota:
    st.warning("⚠️ Target quota reached!")

  st.divider()
  st.subheader("👀 Live Multi-Page Preview")
  render_multipage_survey(active_questions, survey_id, is_preview=True)


# =========================================================
# PAGE 4 & 5: DATA ANALYTICS & EXECUTIVE REPORTS
# =========================================================
elif selected_page in ["Data Analytics", "Executive Reports"]:
  if selected_page == "Data Analytics":
    render_back_nav([
        ("← Overview", "Overview"),
        ("← 1. Brief Studio", "AI Brief Studio"),
        ("← 2. Survey & Link", "Survey & Link"),
    ])
  else:
    render_back_nav([
        ("← Overview", "Overview"),
        ("← 1. Brief Studio", "AI Brief Studio"),
        ("← 2. Survey & Link", "Survey & Link"),
        ("← 3. Data Analytics", "Data Analytics"),
    ])

  title_txt = (
      "Data Analytics & Visual Breakdown"
      if selected_page == "Data Analytics"
      else "Executive Reports & Export"
  )
  st.markdown(
      f'<div class="page-heading">{title_txt}</div>'
      f'<div class="page-desc">Project: <b>{active_project["name"]}</b></div>',
      unsafe_allow_html=True,
  )

  if not df.empty:
    summary_rows = []
    for col in cols:
      counts = df[col].fillna("No Answer").value_counts().reset_index()
      counts.columns = ["Response", "Count (n)"]
      counts["Percentage (%)"] = (counts["Count (n)"] / total_n * 100).round(1)
      summary_rows.append({
          "Question": col,
          "Top Answer (Mode)": counts.iloc[0]["Response"],
          "Top Answer %": f"{counts.iloc[0]['Percentage (%)']}%",
          "Unique Options": len(counts),
          "Total Answered (n)": int(df[col].notna().sum()),
      })
    summary_df = pd.DataFrame(summary_rows)
    ct = pd.DataFrame()

    if selected_page == "Data Analytics":
      m1, m2, m3, m4 = st.columns(4, gap="large")
      m1.markdown(
          f'<div class="kpi-card"><div class="kpi-lbl">Total Responses</div><div class="kpi-val">{total_n}</div></div>',
          unsafe_allow_html=True,
      )
      m2.markdown(
          f'<div class="kpi-card coral"><div class="kpi-lbl">Completeness</div><div class="kpi-val">{completeness}%</div></div>',
          unsafe_allow_html=True,
      )
      m3.markdown(
          f'<div class="kpi-card navy"><div class="kpi-lbl">Questions</div><div class="kpi-val">{len(cols)}</div></div>',
          unsafe_allow_html=True,
      )
      m4.markdown(
          f'<div class="kpi-card sky"><div class="kpi-lbl">Plan Limit</div><div class="kpi-val">{limits["max_responses"]}</div></div>',
          unsafe_allow_html=True,
      )

      st.divider()
      for col in cols:
        counts = df[col].fillna("No Answer").value_counts().reset_index()
        counts.columns = ["Response", "Count (n)"]
        counts["Percentage (%)"] = (counts["Count (n)"] / total_n * 100).round(
            1
        )
        with st.expander(
            f"📊 {col} — Top Answer: {counts.iloc[0]['Response']}"
            f" ({counts.iloc[0]['Percentage (%)']}%)",
            expanded=True,
        ):
          g1, g2 = st.columns([1.2, 1])
          with g1:
            fig_bar = px.bar(
                counts,
                x="Response",
                y="Percentage (%)",
                text="Percentage (%)",
                title=f"{col} (%)",
                color="Response",
                color_discrete_sequence=CHART_PALETTE,
            )
            fig_bar.update_traces(
                texttemplate="%{text}%", textposition="outside"
            )
            fig_bar.update_layout(
                showlegend=False, height=320, plot_bgcolor="white"
            )
            st.plotly_chart(fig_bar, use_container_width=True)
          with g2:
            if len(counts) <= 6:
              fig_pie = px.pie(
                  counts,
                  names="Response",
                  values="Count (n)",
                  hole=0.45,
                  title="Distribution (n)",
                  color_discrete_sequence=CHART_PALETTE,
              )
              fig_pie.update_layout(height=320)
              st.plotly_chart(fig_pie, use_container_width=True)
            st.dataframe(counts, use_container_width=True, hide_index=True)

      if len(cols) >= 2:
        st.divider()
        st.subheader("Cross-Tabulation Analysis (%)")
        c1, c2 = st.columns(2)
        row_var = c1.selectbox("Rows (Segment by):", cols, index=0)
        col_var = c2.selectbox("Columns (Compare):", cols, index=1)
        ct = (
            pd.crosstab(df[row_var], df[col_var], normalize="index") * 100
        ).round(1)
        st.dataframe(ct, use_container_width=True)
        fig_ct = px.bar(
            ct.reset_index().melt(
                id_vars=row_var, var_name=col_var, value_name="Percentage (%)"
            ),
            x=row_var,
            y="Percentage (%)",
            color=col_var,
            barmode="group",
            color_discrete_sequence=CHART_PALETTE,
        )
        fig_ct.update_layout(plot_bgcolor="white")
        st.plotly_chart(fig_ct, use_container_width=True)

      # --- OS CALCULATOR ---
      st.divider()
      st.subheader("📐 OS (Opportunity Score) Calculator")
      st.caption(
          "Formula: OS = Importance + max(Importance - Satisfaction, 0) (Scale:"
          " 1–10)"
      )
      os_data = st.data_editor(
          pd.DataFrame([
              {
                  "Factor": "Free Shipping / Delivery Fees",
                  "Importance": 9.0,
                  "Satisfaction": 4.5,
              },
              {
                  "Factor": "Sizing & Fit Confidence",
                  "Importance": 8.5,
                  "Satisfaction": 5.0,
              },
              {
                  "Factor": "Delivery Speed (1-2 Days)",
                  "Importance": 7.5,
                  "Satisfaction": 6.0,
              },
              {
                  "Factor": "Easy Returns / Refunds",
                  "Importance": 8.0,
                  "Satisfaction": 6.5,
              },
          ]),
          num_rows="dynamic",
          use_container_width=True,
      )
      if not os_data.empty:
        os_data["Gap"] = (os_data["Importance"] - os_data["Satisfaction"]).clip(
            lower=0
        )
        os_data["OS Score"] = (os_data["Importance"] + os_data["Gap"]).round(2)
        os_data = os_data.sort_values("OS Score", ascending=False)
        st.dataframe(os_data, use_container_width=True, hide_index=True)
        fig_os = px.bar(
            os_data,
            x="OS Score",
            y="Factor",
            orientation="h",
            text="OS Score",
            color="OS Score",
            color_continuous_scale=["#0D9488", "#F97316"],
        )
        fig_os.update_layout(
            height=300,
            plot_bgcolor="white",
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(fig_os, use_container_width=True)

      # --- CLUSTERS ---
      st.divider()
      st.subheader("🧩 Respondent Clusters")
      if len(cols) >= 2 and total_n >= 3:
        cluster_cols = st.multiselect(
            "Select columns to cluster respondents:", cols, default=cols[:2]
        )
        if cluster_cols:
          df_c = df.copy()
          encoded = df_c[cluster_cols].apply(
              lambda s: s.astype("category").cat.codes
          )
          n_clusters = st.slider(
              "Number of Clusters:", 2, min(5, total_n), min(3, total_n)
          )
          try:
            from sklearn.cluster import KMeans

            km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            df_c["Cluster"] = [f"Cluster {i+1}" for i in km.fit_predict(encoded)]
          except Exception:
            df_c["Cluster"] = (
                "Cluster "
                + ((encoded.sum(axis=1) % n_clusters) + 1).astype(str)
            )
          c_counts = df_c["Cluster"].value_counts().reset_index()
          c_counts.columns = ["Cluster", "Respondents (n)"]
          c_counts["Share (%)"] = (
              c_counts["Respondents (n)"] / total_n * 100
          ).round(1)
          cl_l, cl_r = st.columns([1, 1.3])
          with cl_l:
            st.dataframe(c_counts, use_container_width=True, hide_index=True)
          with cl_r:
            fig_cl = px.pie(
                c_counts,
                names="Cluster",
                values="Respondents (n)",
                hole=0.45,
                color_discrete_sequence=CHART_PALETTE,
            )
            fig_cl.update_layout(height=280)
            st.plotly_chart(fig_cl, use_container_width=True)
      else:
        st.info("Collect at least 3 responses across 2+ questions for clusters.")

    if selected_page == "Executive Reports":
      top_items = [
          f"**{r['Question']}:** Top response is **{r['Top Answer (Mode)']}**"
          f" ({r['Top Answer %']})."
          for r in summary_rows[:3]
      ]
      tldr_html = "<br>".join([f"• {item}" for item in top_items])
      st.markdown(
          f"""
          <div style="background:linear-gradient(120deg, #0F172A, #134E4A); color:#FFFFFF; border-radius:14px; padding:20px 24px; margin-bottom:22px; border-left:5px solid #F97316;">
              <div style="font-size:11px; font-weight:800; letter-spacing:0.1em; color:#5EEAD4; text-transform:uppercase; margin-bottom:8px;">
                  ⚡ TLDR — Instant Takeaways ({total_n} Responses | {completeness}% Complete)
              </div>
              <div style="font-size:14px; line-height:1.7; color:#E2E8F0;">
                  {tldr_html}
              </div>
          </div>
          """,
          unsafe_allow_html=True,
      )

      st.subheader("Overall Statistical Summary Table")
      st.dataframe(summary_df, use_container_width=True, hide_index=True)

      st.divider()
      st.subheader("AI Executive Summary & Insights")
      if st.button("✨ Generate AI Analysis Summary"):
        if "GEMINI_API_KEY" not in st.secrets:
          st.error("Please add GEMINI_API_KEY in Streamlit Secrets.")
        else:
          with st.spinner("Analyzing survey data..."):
            try:
              prompt = f"""
              Write a concise executive summary for this survey data (Total Responses: {total_n}).
              Include: 1. Executive Overview, 2. Top Key Insights, 3. Actionable Recommendations.

              {summary_df.to_string(index=False)}
              """
              st.session_state.ai_summary = call_gemini_text(prompt)
            except Exception as e:
              st.error(f"Error generating summary: {e}")

      if "ai_summary" in st.session_state:
        st.info(st.session_state.ai_summary)

      st.divider()
      with st.expander("View Raw Survey Data"):
        st.dataframe(df, use_container_width=True)

      buffer = io.BytesIO()
      with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary_Stats", index=False)
        if not ct.empty:
          ct.to_excel(writer, sheet_name="CrossTab_Pct")
        df.to_excel(writer, sheet_name="Raw_Data", index=False)

      st.download_button(
          label="📥 Download Full Excel Statistical Report",
          data=buffer.getvalue(),
          file_name=f"{active_project['name'].replace(' ', '_')}_Report.xlsx",
          mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      )
  else:
    st.info(
        "No responses yet. Share your public survey link from Stage 2 to start"
        " collecting data!"
    )
