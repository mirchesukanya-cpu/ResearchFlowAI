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
        gap: 11px;
        margin-bottom: 22px;
        padding-top: 8px;
    }
    .brand-mark {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #0D9488, #14B8A6);
        color: #FFFFFF !important;
        font-weight: 900;
        font-size: 18px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.35);
    }
    .brand-name {
        font-size: 18px;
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
        letter-spacing: 0.12em;
        color: #64748B !important;
        text-transform: uppercase;
        margin: 14px 0 8px 6px;
    }
    div[data-testid="stSidebar"] .stRadio > div {
        gap: 6px;
    }
    div[data-testid="stSidebar"] .stRadio label {
        padding: 9px 12px;
        border-radius: 10px;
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
        border-radius: 12px;
        padding: 14px;
        margin-top: 26px;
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
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 4px;
    }
    .page-heading {
        font-size: 28px;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .page-desc {
        font-size: 14px;
        color: #475569;
        margin: 4px 0 20px 0;
    }

    /* Hero Card with Navy + Teal Gradient */
    .hero-banner {
        background: linear-gradient(125deg, #0F172A 0%, #134E4A 58%, #0D9488 100%);
        border-radius: 20px;
        padding: 36px 38px;
        color: #FFFFFF;
        margin-bottom: 24px;
        box-shadow: 0 12px 30px rgba(15, 23, 42, 0.14);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 24px;
    }
    .hero-pill {
        display: inline-block;
        background: rgba(249, 115, 22, 0.22);
        border: 1px solid rgba(251, 146, 60, 0.45);
        color: #FED7AA;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 12px;
    }
    .hero-headline {
        font-size: 32px;
        font-weight: 800;
        line-height: 1.18;
        margin: 0 0 10px 0;
        color: #FFFFFF;
    }
    .hero-copy {
        font-size: 14px;
        color: #CBD5E1;
        max-width: 500px;
        line-height: 1.55;
        margin: 0;
    }
    .hero-stats-pill {
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(8px);
        border-radius: 14px;
        padding: 18px 22px;
        min-width: 210px;
        text-align: center;
    }
    .hero-stats-num {
        font-size: 34px;
        font-weight: 800;
        color: #5EEAD4;
        line-height: 1;
    }
    .hero-stats-lbl {
        font-size: 12px;
        color: #E2E8F0;
        margin-top: 6px;
        letter-spacing: 0.03em;
    }

    /* Infographic Pipeline Stepper */
    .pipeline-wrap {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 22px 24px;
        margin: 10px 0 22px 0;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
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
        width: 42px;
        height: 42px;
        margin: 0 auto 8px auto;
        border-radius: 50%;
        font-weight: 800;
        font-size: 14px;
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
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.35);
    }
    .pipe-circle.accent {
        background: #F97316;
        border-color: #F97316;
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(249, 115, 22, 0.3);
    }
    .pipe-title {
        font-size: 13px;
        font-weight: 700;
        color: #0F172A;
    }
    .pipe-sub {
        font-size: 11px;
        color: #64748B;
        margin-top: 2px;
    }
    .pipe-line {
        flex: 0.45;
        height: 3px;
        background: linear-gradient(90deg, #0D9488, #CBD5E1);
        border-radius: 2px;
        margin-bottom: 32px;
    }

    /* Glass KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #0D9488;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }
    .kpi-card.coral { border-left-color: #F97316; }
    .kpi-card.navy  { border-left-color: #0F172A; }
    .kpi-card.sky   { border-left-color: #0284C7; }
    .kpi-lbl {
        font-size: 12px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .kpi-val {
        font-size: 28px;
        font-weight: 800;
        color: #0F172A;
        margin-top: 4px;
    }
    .kpi-note {
        font-size: 12px;
        color: #0D9488;
        margin-top: 2px;
        font-weight: 600;
    }

    /* Workflow Action Cards */
    .stage-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px;
        min-height: 150px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }
    .stage-tag {
        font-size: 11px;
        font-weight: 700;
        color: #0D9488;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 6px;
    }
    .stage-name {
        font-size: 16px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 6px;
    }
    .stage-text {
        font-size: 13px;
        color: #64748B;
        line-height: 1.45;
    }

    /* Buttons */
    div.stButton > button {
        background-color: #0D9488;
        color: #FFFFFF;
        border: none;
        border-radius: 9px;
        padding: 8px 18px;
        font-weight: 600;
        font-size: 13px;
        transition: all 0.15s ease;
    }
    div.stButton > button:hover {
        background-color: #0F766E;
        color: #FFFFFF;
        box-shadow: 0 4px 10px rgba(13, 148, 136, 0.25);
    }
    div.stDownloadButton > button {
        background-color: #0F172A;
        color: #FFFFFF;
        border: none;
        border-radius: 9px;
        font-weight: 600;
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
            <div class="hero-headline" style="font-size:28px;">ResearchFlow AI</div>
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
            <div style="font-size:12px; font-weight:700; color:#FFFFFF; margin-bottom:6px;">
                <span class="status-dot"></span>Live Sync Active
            </div>
            <div style="font-size:12px; color:#94A3B8; line-height:1.45;">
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
  # PAGE 1: OVERVIEW (Executive Infographics + Pipeline)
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
                <div class="hero-headline">Turn raw responses into executive decisions.</div>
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
            <div style="font-size:13px; font-weight:700; color:#0F172A; margin-bottom:16px; text-transform:uppercase; letter-spacing:0.06em;">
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
    k1, k2, k3, k4 = st.columns(4)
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

    st.markdown("<br>", unsafe_allow_html=True)

    # Live Mini-Infographic Charts on Overview
    inf_l, inf_r = st.columns([1.15, 1])
    with inf_l:
      st.subheader("Completion Gauge")
      fig_gauge = go.Figure(
          go.Indicator(
              mode="gauge+number",
              value=completeness_ov if total_n > 0 else 100,
              number={"suffix": "%", "font": {"color": "#0F172A"}},
              title={
                  "text": (
                      "Response Completeness"
                      if total_n > 0
                      else "System Readiness"
                  ),
                  "font": {"size": 14, "color": "#475569"},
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
          height=260,
          margin=dict(l=20, r=20, t=40, b=10),
          paper_bgcolor="white",
      )
      st.plotly_chart(fig_gauge, use_container_width=True)

    with inf_r:
      st.subheader("Quick Actions")
      c_a, c_b = st.columns(2)
      with c_a:
        st.markdown(
            '<div class="stage-card"><div class="stage-tag">Stage 01</div><div class="stage-name">AI Brief Studio</div><div class="stage-text">Generate surveys with Gemini or load UrbanStyle instantly.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Brief Studio →", key="qa_1"):
          st.session_state.nav_page = "AI Brief Studio"
          st.rerun()
      with c_b:
        st.markdown(
            '<div class="stage-card"><div class="stage-tag">Stage 02</div><div class="stage-name">Survey & Link</div><div class="stage-text">Preview live questions and copy your public share URL.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Survey Link →", key="qa_2"):
          st.session_state.nav_page = "Survey & Link"
          st.rerun()

  # =========================================================
  # PAGE 2: AI BRIEF STUDIO
  # =========================================================
  elif selected_page == "AI Brief Studio":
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
        height=130,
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
  # PAGE 3: SURVEY & LINK
  # =========================================================
  elif selected_page == "Survey & Link":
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
    render_survey(active_questions)

  # =========================================================
  # PAGE 4 & 5: DATA ANALYTICS & EXECUTIVE REPORTS
  # =========================================================
  elif selected_page in ["Data Analytics", "Executive Reports"]:
    title_txt = (
        "Data Analytics & Visual Breakdown"
        if selected_page == "Data Analytics"
        else "Executive Reports & Export"
    )
    st.markdown(
        f"""
        <div class="page-heading">{title_txt}</div>
        <div class="page-desc">Interactive charts, cross-tabs, and AI summaries powered by live data.</div>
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
        m1, m2, m3, m4 = st.columns(4)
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

      if selected_page == "Executive Reports":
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
