import io
import json
from google import genai
from google.genai import types
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_gsheets import GSheetsConnection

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
        margin-top: 28px;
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

    /* Spacious & Bold Typography */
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

    /* Hero Card with Navy + Teal Gradient */
    .hero-banner {
        background: linear-gradient(125deg, #0F172A 0%, #134E4A 58%, #0D9488 100%);
        border-radius: 22px;
        padding: 46px 44px;
        color: #FFFFFF;
        margin-bottom: 30px;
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
        font-size: 40px;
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
        min-width: 230px;
        text-align: center;
    }
    .hero-stats-num {
        font-size: 44px;
        font-weight: 800;
        color: #5EEAD4;
        line-height: 1;
    }
    .hero-stats-lbl {
        font-size: 13px;
        color: #E2E8F0;
        margin-top: 8px;
        letter-spacing: 0.03em;
    }

    /* Infographic Pipeline Stepper */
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
        position: relative;
    }
    .pipe-node {
        text-align: center;
        flex: 1;
        z-index: 2;
    }
    .pipe-circle {
        width: 48px;
        height: 48px;
        margin: 0 auto 10px auto;
        border-radius: 50%;
        font-weight: 800;
        font-size: 15px;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 2px solid #CBD5E1;
        background: #F8FAFC;
        color: #475569;
    }
    .pipe-circle.active {
        background: #0D9488;
        border-color: #0D9488;
        color: #FFFFFF;
        box-shadow: 0 5px 14px rgba(13, 148, 136, 0.35);
    }
    .pipe-circle.accent {
        background: #F97316;
        border-color: #F97316;
        color: #FFFFFF;
        box-shadow: 0 5px 14px rgba(249, 115, 22, 0.3);
    }
    .pipe-title {
        font-size: 15px;
        font-weight: 700;
        color: #0F172A;
    }
    .pipe-sub {
        font-size: 12px;
        color: #64748B;
        margin-top: 3px;
    }
    .pipe-line {
        flex: 0.45;
        height: 3px;
        background: linear-gradient(90deg, #0D9488, #CBD5E1);
        border-radius: 2px;
        margin-bottom: 36px;
    }

    /* Glass KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #0D9488;
        border-radius: 14px;
        padding: 20px 22px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        margin-bottom: 12px;
    }
    .kpi-card.coral { border-left-color: #F97316; }
    .kpi-card.navy  { border-left-color: #0F172A; }
    .kpi-card.sky   { border-left-color: #0284C7; }
    .kpi-lbl {
        font-size: 12px;
        font-weight: 700;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .kpi-val {
        font-size: 34px;
        font-weight: 800;
        color: #0F172A;
        margin-top: 6px;
        line-height: 1.1;
    }
    .kpi-note {
        font-size: 13px;
        color: #0D9488;
        margin-top: 4px;
        font-weight: 600;
    }

    /* Spacious Workflow Action Cards */
    .stage-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 26px 26px 22px 26px;
        min-height: 165px;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
        margin-bottom: 12px;
        transition: all 0.18s ease;
    }
    .stage-card:hover {
        border-color: #0D9488;
        box-shadow: 0 6px 18px rgba(13, 148, 136, 0.10);
    }
    .stage-tag {
        display: inline-block;
        font-size: 11px;
        font-weight: 800;
        color: #0D9488;
        background: #CCFBF1;
        padding: 4px 10px;
        border-radius: 999px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 12px;
    }
    .stage-tag.coral {
        color: #C2410C;
        background: #FFEDD5;
    }
    .stage-tag.navy {
        color: #0F172A;
        background: #E2E8F0;
    }
    .stage-tag.sky {
        color: #0369A1;
        background: #E0F2FE;
    }
    .stage-name {
        font-size: 20px;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 8px;
    }
    .stage-text {
        font-size: 14px;
        color: #475569;
        line-height: 1.55;
    }

    /* Buttons */
    div.stButton > button {
        background-color: #0D9488;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 700;
        font-size: 14px;
        transition: all 0.15s ease;
    }
    div.stButton > button:hover {
        background-color: #0F766E;
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.28);
    }
    div.stDownloadButton > button {
        background-color: #0F172A;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        font-size: 14px;
    }
    div.stDownloadButton > button:hover {
        background-color: #1E293B;
        color: #5EEAD4;
    }
</style>
""",
    unsafe_allow_html=True,
)

conn = st.connection("gsheets", type=GSheetsConnection)
survey_id = st.query_params.get("survey_id", "1")
mode = st.query_params.get("mode", "survey")

DEFAULT_QUESTIONS = [
    {
        "id": "Q1",
        "text": "How often do you typically purchase clothing or fashion accessories online?",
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
        "text": "In the past 3 months, have you ever added items to your cart on UrbanStyle but left the site without placing the order?",
        "type": "radio",
        "options": ["Yes", "No", "I have not visited UrbanStyle"],
        "skip_logic": None,
    },
    {
        "id": "Q3",
        "text": "What were the primary reasons you did not complete your purchase on UrbanStyle? (Select up to 3)",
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
        "text": "Compared to other online fashion retailers (such as Myntra or Ajio), how would you rate UrbanStyle on overall value and convenience?",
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
        "text": "Which of the following incentives would most effectively encourage you to complete an order left in your shopping cart?",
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

URBANSTYLE_TEMPLATE = DEFAULT_QUESTIONS
CHART_PALETTE = [
    "#0D9488",
    "#0F172A",
    "#F97316",
    "#0284C7",
    "#6366F1",
    "#14B8A6",
    "#FB923C",
]


def save_active_questions(sid, questions_list):
  clean_sid = str(sid).strip()
  try:
    df_s = conn.read(worksheet="Active_Survey", ttl=60)
    df_s["Survey_ID_Clean"] = (
        df_s["Survey_ID"]
        .astype(str)
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )
    df_s = df_s[df_s["Survey_ID_Clean"] != clean_sid].drop(
        columns=["Survey_ID_Clean"]
    )
  except Exception:
    df_s = pd.DataFrame(columns=["Survey_ID", "Questions_JSON"])

  new_row = pd.DataFrame([{
      "Survey_ID": clean_sid,
      "Questions_JSON": json.dumps(questions_list),
  }])
  updated = pd.concat([df_s, new_row], ignore_index=True)
  conn.update(worksheet="Active_Survey", data=updated)
  st.cache_data.clear()


def load_active_questions(sid):
  clean_sid = str(sid).strip()
  try:
    df_s = conn.read(worksheet="Active_Survey", ttl=60)
    df_s["Survey_ID_Clean"] = (
        df_s["Survey_ID"]
        .astype(str)
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )
    match = df_s[df_s["Survey_ID_Clean"] == clean_sid]
    if not match.empty:
      return json.loads(match.iloc[-1]["Questions_JSON"])
  except Exception as e:
    st.warning(f"Using default UrbanStyle questions (Sheets note: {e})")
  return DEFAULT_QUESTIONS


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
      config=types.GenerateContentConfig(
          temperature=0.4,
      ),
  )
  return response.text


def render_survey(questions):
  st.write("Thank you for participating in this research study.")
  answers = {"Survey_ID": str(survey_id)}

  for q in questions:
    q_id = str(q.get("id", q.get("text", "Q")))
    q_text = q.get("text", q_id)
    q_type = str(q.get("type", "text")).lower()
    options = q.get("options") or []

    skip = q.get("skip_logic")
    if isinstance(skip, dict) and "if" in skip and "equals" in skip:
      dep_val = answers.get(skip["if"])
      if dep_val != skip["equals"]:
        answers[q_id] = "Not applicable"
        continue

    if q_type in ["radio", "single_choice", "single"] and options:
      answers[q_id] = st.radio(q_text, options, key=f"q_{q_id}")
    elif q_type in ["selectbox", "dropdown"] and options:
      answers[q_id] = st.selectbox(q_text, options, key=f"q_{q_id}")
    elif q_type in ["multiselect", "multiple_choice", "multi"] and options:
      selected = st.multiselect(q_text, options, key=f"q_{q_id}")
      answers[q_id] = ", ".join(selected)
    else:
      answers[q_id] = st.text_input(q_text, key=f"q_{q_id}")

  if st.button("Submit Survey"):
    try:
      existing_data = conn.read(ttl=30)
    except Exception:
      existing_data = pd.DataFrame()

    new_row = pd.DataFrame([answers])
    updated_df = pd.concat([existing_data, new_row], ignore_index=True)
    conn.update(data=updated_df)
    st.cache_data.clear()
    st.success("Thank you! Your response has been saved permanently.")


def render_back_nav(items):
  """items: list of (button_label, target_nav_page)"""
  cols = st.columns(len(items) + 1)
  for idx, (label, target) in enumerate(items):
    with cols[idx]:
      if st.button(
          label, key=f"back_{target}_{idx}", use_container_width=True
      ):
        st.session_state.nav_page = target
        st.rerun()
  st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


active_questions = load_active_questions(survey_id)

if mode == "admin":
  admin_password = st.secrets.get("ADMIN_PASSWORD", "")
  if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

  if not st.session_state.admin_authenticated:
    st.markdown(
        """
        <div class="hero-banner" style="max-width:520px; margin: 50px auto; flex-direction:column; text-align:center;">
            <div class="hero-pill">Executive Workspace</div>
            <div class="hero-headline" style="font-size:32px;">ResearchFlow AI</div>
            <p class="hero-copy">Sign in to manage research briefs, live questionnaires, and visual analytics.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
      pwd = st.text_input("Admin Password", type="password")
      if st.button("Enter Workspace"):
        if admin_password and pwd == admin_password:
          st.session_state.admin_authenticated = True
          st.rerun()
        else:
          st.error("Incorrect password (or ADMIN_PASSWORD not set in Secrets).")
    st.stop()

  nav_options = [
      "Overview",
      "AI Brief Studio",
      "Survey & Link",
      "Data Analytics",
      "Executive Reports",
  ]
  if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Overview"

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

    st.markdown(
        f"""
        <div class="status-box">
            <div style="font-size:13px; font-weight:700; color:#FFFFFF; margin-bottom:6px;">
                <span class="status-dot"></span>Live Sync Active
            </div>
            <div style="font-size:12px; color:#94A3B8; line-height:1.55;">
                Active Study: <b style="color:#E2E8F0;">Survey #{survey_id}</b><br>
                Questions Loaded: <b style="color:#5EEAD4;">{len(active_questions)}</b><br>
                Cache Window: 60s
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

  # Top Bar
  t_left, t_right = st.columns([4, 1])
  with t_left:
    st.markdown(
        f'<div class="crumb">Workspace / {selected_page}</div>',
        unsafe_allow_html=True,
    )
  with t_right:
    if st.button("+ New Study"):
      st.session_state.nav_page = "AI Brief Studio"
      st.rerun()

  # =========================================================
  # PAGE 1: OVERVIEW (Spacious Layout + All 4 Stage Cards)
  # =========================================================
  if selected_page == "Overview":
    try:
      df_ov = conn.read(ttl=30)
    except Exception:
      df_ov = pd.DataFrame()

    total_n = len(df_ov) if not df_ov.empty else 0
    q_count = len(active_questions)
    cols_ov = (
        [c for c in df_ov.columns if c != "Survey_ID"]
        if not df_ov.empty
        else []
    )
    completeness_ov = (
        round(
            (df_ov[cols_ov].notna().sum().sum() / (total_n * len(cols_ov)))
            * 100,
            1,
        )
        if total_n > 0 and len(cols_ov) > 0
        else 0
    )

    st.markdown(
        f"""
        <div class="hero-banner">
            <div>
                <div class="hero-pill">UrbanStyle Market Intelligence</div>
                <div class="hero-headline">Turn raw responses into<br>executive decisions.</div>
                <p class="hero-copy">
                    Design AI-powered surveys, distribute live public links synced to Google Sheets,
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

    # Visual Pipeline Infographic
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

    # KPI Strip
    k1, k2, k3, k4 = st.columns(4, gap="large")
    k1.markdown(
        f'<div class="kpi-card"><div class="kpi-lbl">Responses</div><div class="kpi-val">{total_n}</div><div class="kpi-note">Live Google Sheet</div></div>',
        unsafe_allow_html=True,
    )
    k2.markdown(
        f'<div class="kpi-card coral"><div class="kpi-lbl">Data Quality</div><div class="kpi-val">{completeness_ov}%</div><div class="kpi-note">Completeness Score</div></div>',
        unsafe_allow_html=True,
    )
    k3.markdown(
        f'<div class="kpi-card navy"><div class="kpi-lbl">Questions</div><div class="kpi-val">{q_count}</div><div class="kpi-note">With Skip Logic</div></div>',
        unsafe_allow_html=True,
    )
    k4.markdown(
        f'<div class="kpi-card sky"><div class="kpi-lbl">Active Study</div><div class="kpi-val">#{survey_id}</div><div class="kpi-note">Public Link Ready</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-label">Explore Your Workspace</div>',
        unsafe_allow_html=True,
    )

    # Row 1: Stage 01 & Stage 02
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
          '<div class="stage-card"><div class="stage-tag sky">Stage 02</div><div class="stage-name">Survey & Link</div><div class="stage-text">Preview live questions, track response quotas, upload saved JSON files, and copy your public share URL.</div></div>',
          unsafe_allow_html=True,
      )
      if st.button("Open Survey Link →", key="qa_2", use_container_width=True):
        st.session_state.nav_page = "Survey & Link"
        st.rerun()

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # Row 2: Stage 03 & Stage 04
    r2_a, r2_b = st.columns(2, gap="large")
    with r2_a:
      st.markdown(
          '<div class="stage-card"><div class="stage-tag navy">Stage 03</div><div class="stage-name">Data Analytics</div><div class="stage-text">Explore charts, cross-tabs, Opportunity Score (OS) calculations, and respondent clusters.</div></div>',
          unsafe_allow_html=True,
      )
      if st.button(
          "Open Data Analytics →", key="qa_3", use_container_width=True
      ):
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

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Completion Gauge Below
    st.markdown(
        '<div class="section-label">System & Data Readiness</div>',
        unsafe_allow_html=True,
    )
    fig_gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=completeness_ov if total_n > 0 else 100,
            number={
                "suffix": "%",
                "font": {"color": "#0F172A", "size": 46},
            },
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
        height=270,
        margin=dict(l=30, r=30, t=40, b=10),
        paper_bgcolor="white",
    )
    st.plotly_chart(fig_gauge, use_container_width=True)

  # =========================================================
  # PAGE 2: AI BRIEF STUDIO
  # =========================================================
  elif selected_page == "AI Brief Studio":
    render_back_nav([("← Overview", "Overview")])
    st.markdown(
        """
        <div class="page-heading">AI Questionnaire Generator</div>
        <div class="page-desc">Transform any research brief into structured JSON questions with skip logic.</div>
        """,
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
        st.session_state.generated_questions = URBANSTYLE_TEMPLATE
        st.success("UrbanStyle template loaded! Click Launch below.")

    if gen_clicked:
      if not brief.strip():
        st.warning("Please enter a research brief first.")
      elif "GEMINI_API_KEY" not in st.secrets:
        st.error("Please add GEMINI_API_KEY in Streamlit Settings → Secrets.")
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
            questions = call_gemini_json(prompt)
            st.session_state.generated_questions = questions
            st.success("Questionnaire generated!")
          except Exception as e:
            st.error(
                f"API busy/error: {e}. You can click 'Load UrbanStyle Template"
                " (Instant)' to continue without waiting."
            )

    if "generated_questions" in st.session_state:
      gq = st.session_state.generated_questions
      st.json(gq)
      col_a, col_b = st.columns(2)
      with col_a:
        if st.button("🚀 Launch This Survey Live"):
          try:
            save_active_questions(survey_id, gq)
            st.success(f"Survey #{survey_id} is now LIVE for everyone!")
            st.rerun()
          except Exception as e:
            st.error(
                f"Could not save to 'Active_Survey' tab in Google Sheets: {e}"
            )
      with col_b:
        st.download_button(
            "Download Questionnaire JSON",
            data=json.dumps(gq, indent=2),
            file_name="questionnaire.json",
            mime="application/json",
        )

  # =========================================================
  # PAGE 3: SURVEY & LINK (+ QUOTAS)
  # =========================================================
  elif selected_page == "Survey & Link":
    render_back_nav([
        ("← Overview", "Overview"),
        ("← 1. Brief Studio", "AI Brief Studio"),
    ])
    st.markdown(
        f"""
        <div class="page-heading">Survey Preview & Public Link (#{survey_id})</div>
        <div class="page-desc">Share this link with respondents — every submission syncs automatically.</div>
        """,
        unsafe_allow_html=True,
    )

    public_url = f"https://researchflowai-f8pqbsuj748jmxqkzyzpk6.streamlit.app/?survey_id={survey_id}"
    st.code(public_url, language="text")

    with st.expander("Admin: Upload a Saved Questionnaire (JSON)"):
      uploaded_file = st.file_uploader(
          "Upload questionnaire.json", type=["json"]
      )
      if uploaded_file is not None:
        try:
          loaded_q = json.load(uploaded_file)
          if isinstance(loaded_q, list) and len(loaded_q) > 0:
            if st.button("Save Uploaded Survey Live"):
              save_active_questions(survey_id, loaded_q)
              st.success(f"Saved {len(loaded_q)} questions live for everyone!")
              st.rerun()
        except Exception as e:
          st.error(f"Invalid JSON file: {e}")

    st.divider()

    # --- QUOTA TRACKER ---
    st.subheader("🎯 Survey Quotas")
    q_c1, q_c2 = st.columns(2)
    target_total = q_c1.number_input(
        "Target Total Responses:", min_value=1, value=100, step=10
    )
    try:
      df_q = conn.read(ttl=30)
      if "Survey_ID" in df_q.columns:
        df_q = df_q[df_q["Survey_ID"].astype(str) == str(survey_id)]
      current_n = len(df_q)
    except Exception:
      df_q = pd.DataFrame()
      current_n = 0

    pct_done = min(current_n / target_total, 1.0)
    st.progress(pct_done)
    st.caption(
        f"**{current_n} / {target_total}** responses collected"
        f" ({round(pct_done * 100, 1)}%)"
    )

    if current_n >= target_total:
      st.warning(
          "⚠️ Target quota reached! Consider closing the link or increasing the"
          " quota."
      )

    st.divider()
    render_survey(active_questions)

  # =========================================================
  # PAGE 4 & 5: DATA ANALYTICS (+ OS & CLUSTERS) & EXECUTIVE REPORTS (+ TLDR)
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
        f"""
        <div class="page-heading">{title_txt}</div>
        <div class="page-desc">Interactive charts, cross-tabs, OS calculations, clusters, and executive summaries.</div>
        """,
        unsafe_allow_html=True,
    )

    try:
      df = conn.read(ttl=30)
    except Exception:
      df = pd.DataFrame()

    if not df.empty:
      if "Survey_ID" in df.columns:
        survey_options = ["All Surveys"] + sorted(
            df["Survey_ID"].dropna().astype(str).unique().tolist()
        )
        selected_survey = st.selectbox("Filter by Survey ID:", survey_options)
        if selected_survey != "All Surveys":
          df = df[df["Survey_ID"].astype(str) == selected_survey]

      cols = [c for c in df.columns if c != "Survey_ID"]
      total_resp = len(df)
      total_questions = len(cols)
      unique_surveys = (
          df["Survey_ID"].nunique() if "Survey_ID" in df.columns else 1
      )
      completeness = (
          round(
              (df[cols].notna().sum().sum() / (total_resp * len(cols))) * 100, 1
          )
          if total_resp > 0 and len(cols) > 0
          else 0
      )

      summary_rows = []
      for col in cols:
        counts = df[col].fillna("No Answer").value_counts().reset_index()
        counts.columns = ["Response", "Count (n)"]
        counts["Percentage (%)"] = (
            counts["Count (n)"] / total_resp * 100
        ).round(1)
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
            f'<div class="kpi-card"><div class="kpi-lbl">Total Responses</div><div class="kpi-val">{total_resp}</div></div>',
            unsafe_allow_html=True,
        )
        m2.markdown(
            f'<div class="kpi-card coral"><div class="kpi-lbl">Completeness</div><div class="kpi-val">{completeness}%</div></div>',
            unsafe_allow_html=True,
        )
        m3.markdown(
            f'<div class="kpi-card navy"><div class="kpi-lbl">Active Surveys</div><div class="kpi-val">{unique_surveys}</div></div>',
            unsafe_allow_html=True,
        )
        m4.markdown(
            f'<div class="kpi-card sky"><div class="kpi-lbl">Questions</div><div class="kpi-val">{total_questions}</div></div>',
            unsafe_allow_html=True,
        )

        st.divider()
        for col in cols:
          counts = df[col].fillna("No Answer").value_counts().reset_index()
          counts.columns = ["Response", "Count (n)"]
          counts["Percentage (%)"] = (
              counts["Count (n)"] / total_resp * 100
          ).round(1)
          top_answer = counts.iloc[0]["Response"]
          top_pct = counts.iloc[0]["Percentage (%)"]

          with st.expander(
              f"📊 {col}  —  Top Answer: {top_answer} ({top_pct}%)",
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
          ct_count = pd.crosstab(df[row_var], df[col_var])

          st.dataframe(ct, use_container_width=True)
          fig_ct = px.bar(
              ct.reset_index().melt(
                  id_vars=row_var, var_name=col_var, value_name="Percentage (%)"
              ),
              x=row_var,
              y="Percentage (%)",
              color=col_var,
              barmode="group",
              title=f"{col_var} by {row_var} (%)",
              color_discrete_sequence=CHART_PALETTE,
          )
          fig_ct.update_layout(plot_bgcolor="white")
          st.plotly_chart(fig_ct, use_container_width=True)
          with st.expander("View Raw Cross-tab Counts (n)"):
            st.dataframe(ct_count, use_container_width=True)

        # --- OS (OPPORTUNITY SCORE) CALCULATOR ---
        st.divider()
        st.subheader("📐 OS (Opportunity Score) Calculator")
        st.caption(
            "Formula: OS = Importance + max(Importance - Satisfaction, 0)"
            "  (Scale: 1–10)"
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
          os_data["Gap"] = (
              os_data["Importance"] - os_data["Satisfaction"]
          ).clip(lower=0)
          os_data["OS Score"] = (os_data["Importance"] + os_data["Gap"]).round(
              2
          )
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
              title="Priority Ranking by Opportunity Score (OS)",
          )
          fig_os.update_layout(
              height=300,
              plot_bgcolor="white",
              yaxis={"categoryorder": "total ascending"},
          )
          st.plotly_chart(fig_os, use_container_width=True)

        # --- CLUSTERS (RESPONDENT SEGMENTATION) ---
        st.divider()
        st.subheader("🧩 Respondent Clusters")
        if len(cols) >= 2 and total_resp >= 3:
          cluster_cols = st.multiselect(
              "Select columns to group respondents into clusters:",
              cols,
              default=cols[:2],
          )
          if cluster_cols:
            df_c = df.copy()
            encoded = df_c[cluster_cols].apply(
                lambda s: s.astype("category").cat.codes
            )
            n_clusters = st.slider(
                "Number of Clusters:", 2, min(5, total_resp), min(3, total_resp)
            )
            try:
              from sklearn.cluster import KMeans

              km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
              df_c["Cluster"] = [
                  f"Cluster {i+1}" for i in km.fit_predict(encoded)
              ]
            except Exception:
              df_c["Cluster"] = (
                  "Cluster "
                  + ((encoded.sum(axis=1) % n_clusters) + 1).astype(str)
              )

            c_counts = df_c["Cluster"].value_counts().reset_index()
            c_counts.columns = ["Cluster", "Respondents (n)"]
            c_counts["Share (%)"] = (
                c_counts["Respondents (n)"] / total_resp * 100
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
                  title="Cluster Distribution",
              )
              fig_cl.update_layout(height=280)
              st.plotly_chart(fig_cl, use_container_width=True)
        else:
          st.info(
              "Collect at least 3 responses across 2+ questions to generate"
              " clusters."
          )

      if selected_page == "Executive Reports":
        # --- INSTANT TLDR (ZERO API QUOTA NEEDED) ---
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
                    ⚡ TLDR — Instant Takeaways ({total_resp} Responses | {completeness}% Complete)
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
                stats_text = summary_df.to_string(index=False)
                prompt = f"""
                You are a senior market research analyst.
                Write a clear, concise executive summary report for the following survey data (Total Responses: {total_resp}).
                Include:
                1. **Executive Overview** (2 sentences)
                2. **Top Key Insights** (3–4 bullet points with exact numbers & %)
                3. **Actionable Recommendations** (2–3 concise bullets)

                Statistical Summary:
                {stats_text}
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
            file_name="ResearchFlowAI_Statistical_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    else:
      st.info(
          "No responses yet. Share your public survey link to start collecting"
          " data!"
      )

else:
  st.markdown(
      '<div class="page-heading" style="margin-bottom:8px;">ResearchFlow AI'
      " Survey</div>",
      unsafe_allow_html=True,
  )
  render_survey(active_questions)
