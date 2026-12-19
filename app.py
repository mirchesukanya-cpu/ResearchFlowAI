import base64
import io
import json
import math
from google import genai
from google.genai import types
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import streamlit as st
from supabase import Client, create_client

st.set_page_config(
    page_title="ResearchFlow AI",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Executive Palette: Midnight Navy (#0F172A) + Teal (#0D9488) + Coral (#E11D48 / #F97316) ---
st.markdown(
    """
<style>
    .stApp {
        background-color: #F4F6F9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    header[data-testid="stHeader"] { background: transparent; }

    /* Dark Executive Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        border-right: 1px solid #334155;
    }
    section[data-testid="stSidebar"] * { color: #E2E8F0 !important; }
    .brand-row {
        display: flex; align-items: center; gap: 12px;
        margin-bottom: 24px; padding-top: 8px;
    }
    .brand-mark {
        width: 38px; height: 38px; border-radius: 10px;
        background: linear-gradient(135deg, #0D9488, #14B8A6);
        color: #FFFFFF !important; font-weight: 900; font-size: 19px;
        display: flex; align-items: center; justify-content: center;
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.35);
    }
    .brand-name {
        font-size: 20px; font-weight: 800; letter-spacing: -0.02em; color: #FFFFFF !important;
    }
    .brand-name span { color: #2DD4BF !important; }
    .nav-label {
        font-size: 10px; font-weight: 700; letter-spacing: 0.14em;
        color: #64748B !important; text-transform: uppercase; margin: 16px 0 8px 6px;
    }
    div[data-testid="stSidebar"] .stRadio > div { gap: 6px; }
    div[data-testid="stSidebar"] .stRadio label {
        padding: 9px 14px; border-radius: 10px; font-size: 14px;
        border: 1px solid transparent; transition: all 0.18s ease;
    }
    div[data-testid="stSidebar"] .stRadio label:hover {
        background-color: rgba(20, 184, 166, 0.14);
        border-color: rgba(45, 212, 191, 0.3);
    }
    .status-box {
        background: rgba(15, 23, 42, 0.65); border: 1px solid #334155;
        border-radius: 14px; padding: 14px; margin-top: 18px;
    }
    .status-dot {
        display: inline-block; width: 8px; height: 8px; border-radius: 50%;
        background-color: #2DD4BF; margin-right: 6px; box-shadow: 0 0 8px #2DD4BF;
    }

    /* Zoho-Inspired Summary & Row Cards */
    .zoho-stat-card {
        background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px;
        padding: 32px 24px; text-align: center;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }
    .zoho-big-num { font-size: 56px; font-weight: 300; color: #0F172A; line-height: 1; }
    .zoho-big-lbl {
        font-size: 12px; font-weight: 700; color: #64748B;
        letter-spacing: 0.12em; text-transform: uppercase; margin-top: 8px; margin-bottom: 22px;
    }
    .zoho-sub-row {
        display: flex; justify-content: center; align-items: center; gap: 10px;
        padding: 12px 0; border-top: 1px solid #F1F5F9;
        font-size: 13px; font-weight: 700; letter-spacing: 0.06em; color: #475569;
    }
    .zoho-sub-num { font-size: 20px; font-weight: 800; color: #0D9488; }
    .zoho-sub-num.muted { color: #F97316; }

    .badge-live {
        display: inline-block; background: #DCFCE7; color: #15803D;
        font-size: 11px; font-weight: 800; padding: 3px 10px; border-radius: 999px;
        letter-spacing: 0.05em;
    }
    .badge-paused {
        display: inline-block; background: #FEE2E2; color: #B91C1C;
        font-size: 11px; font-weight: 800; padding: 3px 10px; border-radius: 999px;
        letter-spacing: 0.05em;
    }

    /* Typography */
    .crumb {
        font-size: 12px; font-weight: 700; color: #64748B;
        text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px;
    }
    .page-heading {
        font-size: 32px; font-weight: 800; color: #0F172A;
        letter-spacing: -0.025em; margin: 0; line-height: 1.2;
    }
    .page-desc { font-size: 15px; color: #475569; margin: 6px 0 22px 0; }

    /* KPI Cards */
    .kpi-card {
        background: #FFFFFF; border: 1px solid #E2E8F0;
        border-left: 5px solid #0D9488; border-radius: 14px;
        padding: 18px 20px; box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04); margin-bottom: 12px;
    }
    .kpi-card.coral { border-left-color: #F97316; }
    .kpi-card.navy  { border-left-color: #0F172A; }
    .kpi-card.sky   { border-left-color: #0284C7; }
    .kpi-lbl { font-size: 11px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.06em; }
    .kpi-val { font-size: 30px; font-weight: 800; color: #0F172A; margin-top: 6px; line-height: 1.1; }
    .kpi-note { font-size: 12px; color: #0D9488; margin-top: 4px; font-weight: 600; }

    /* Public Multi-Page Survey Card */
    .survey-card {
        background: #FFFFFF; border: 1px solid #E2E8F0;
        border-top: 5px solid #0D9488; border-radius: 18px;
        padding: 34px 36px; box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
        margin: 16px 0 20px 0;
    }
    .survey-step-badge {
        display: inline-block; background: #CCFBF1; color: #0F766E;
        font-size: 12px; font-weight: 800; letter-spacing: 0.06em;
        text-transform: uppercase; padding: 4px 12px; border-radius: 999px; margin-bottom: 14px;
    }
    .survey-q-title { font-size: 22px; font-weight: 700; color: #0F172A; line-height: 1.35; }

    /* Buttons */
    div.stButton > button {
        background-color: #0D9488; color: #FFFFFF; border: none;
        border-radius: 10px; padding: 9px 18px; font-weight: 700; font-size: 14px;
    }
    div.stButton > button:hover { background-color: #0F766E; color: #FFFFFF; }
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

# --- Owner Emails (Always Unlimited & Free) ---
OWNER_EMAILS = ["mirchesukanya@gmail.com"]

PLAN_LIMITS = {
    "free": {
        "max_projects": 2,
        "max_responses": 100,
        "label": "Free Trial (2 Projects)",
        "price": "₹0",
        "billing": "First 2 studies free",
    },
    "weekly": {
        "max_projects": 5,
        "max_responses": 1000,
        "label": "Weekly Pass (₹499/week)",
        "price": "₹499",
        "billing": "Per Week • Ideal for short studies",
    },
    "monthly": {
        "max_projects": 20,
        "max_responses": 5000,
        "label": "Monthly Plan (₹1,499/mo)",
        "price": "₹1,499",
        "billing": "Per Month • Standard Agencies",
    },
    "yearly": {
        "max_projects": 999,
        "max_responses": 999999,
        "label": "Yearly Enterprise (₹11,999/yr)",
        "price": "₹11,999",
        "billing": "Per Year • Save 33% (Unlimited)",
    },
    "owner": {
        "max_projects": 999999,
        "max_responses": 999999,
        "label": "👑 Owner (Unlimited • Free)",
        "price": "₹0",
        "billing": "Admin Access",
    },
}

SUPPORTED_LANGS = {
    "en": "English (Global)",
    "hi": "Hindi (हिन्दी)",
    "mr": "Marathi (मराठी)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",
    "bn": "Bengali (বাংলা)",
    "gu": "Gujarati (ગુજરાતી)",
    "es": "Spanish (Español)",
    "fr": "French (Français)",
    "de": "German (Deutsch)",
    "ar": "Arabic (العربية)",
    "ja": "Japanese (日本語)",
    "zh": "Chinese (中文)",
}

# --- Built-in International Localization Dictionary ---
COUNTRY_DATA = {
    "India": {
        "code": "IN",
        "currency_symbol": "₹",
        "currency_code": "INR",
        "states_cities": {
            "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik"],
            "Karnataka": ["Bengaluru", "Mysuru", "Mangaluru"],
            "Delhi NCR": ["New Delhi", "Gurugram", "Noida"],
            "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai"],
            "West Bengal": ["Kolkata", "Siliguri"],
        },
        "income_brackets": [
            "Below ₹3,00,000 / year",
            "₹3,00,000 – ₹7,00,000 / year",
            "₹7,00,000 – ₹15,00,000 / year",
            "₹15,00,000 – ₹30,00,000 / year",
            "Above ₹30,00,000 / year",
        ],
        "education_levels": [
            "High School (10th / SSC)",
            "Higher Secondary (12th / HSC)",
            "Graduate (B.A / B.Com / B.Sc / B.Tech)",
            "Post-Graduate (M.A / M.Sc / MBA / M.Tech)",
            "Doctorate (Ph.D.)",
        ],
    },
    "South Korea": {
        "code": "KR",
        "currency_symbol": "₩",
        "currency_code": "KRW",
        "states_cities": {
            "Seoul Capital Area": ["Seoul", "Incheon", "Suwon", "Seongnam"],
            "Busan Region": ["Busan", "Ulsan"],
            "Daegu-Gyeongbuk": ["Daegu", "Pohang"],
            "Gwangju-Jeolla": ["Gwangju", "Jeonju"],
            "Jeju": ["Jeju City", "Seogwipo"],
        },
        "income_brackets": [
            "Under ₩30,000,000 / year",
            "₩30,000,000 – ₩50,000,000 / year",
            "₩50,000,000 – ₩80,000,000 / year",
            "₩80,000,000 – ₩120,000,000 / year",
            "Over ₩120,000,000 / year",
        ],
        "education_levels": [
            "Middle School (중학교)",
            "High School (고등학교)",
            "Associate Degree / Junior College (전문학사)",
            "Bachelor's Degree (학사)",
            "Master's / Doctoral Degree (석사 / 박사)",
        ],
    },
    "United States": {
        "code": "US",
        "currency_symbol": "$",
        "currency_code": "USD",
        "states_cities": {
            "California": ["Los Angeles", "San Francisco", "San Diego", "San Jose"],
            "New York": ["New York City", "Buffalo", "Albany"],
            "Texas": ["Houston", "Austin", "Dallas"],
            "Illinois": ["Chicago", "Naperville"],
            "Florida": ["Miami", "Orlando", "Tampa"],
        },
        "income_brackets": [
            "Under $35,000 / year",
            "$35,000 – $75,000 / year",
            "$75,000 – $125,000 / year",
            "$125,000 – $200,000 / year",
            "Over $200,000 / year",
        ],
        "education_levels": [
            "High School Diploma / GED",
            "Some College / Associate Degree",
            "Bachelor's Degree (BA / BS)",
            "Master's Degree (MA / MS / MBA)",
            "Doctoral / Professional Degree (PhD / JD / MD)",
        ],
    },
    "United Kingdom": {
        "code": "UK",
        "currency_symbol": "£",
        "currency_code": "GBP",
        "states_cities": {
            "Greater London": ["London"],
            "North West": ["Manchester", "Liverpool"],
            "West Midlands": ["Birmingham", "Coventry"],
            "Scotland": ["Edinburgh", "Glasgow"],
            "Wales": ["Cardiff", "Swansea"],
        },
        "income_brackets": [
            "Under £25,000 / year",
            "£25,000 – £45,000 / year",
            "£45,000 – £75,000 / year",
            "£75,000 – £120,000 / year",
            "Over £120,000 / year",
        ],
        "education_levels": [
            "GCSEs / O-Levels",
            "A-Levels / BTEC",
            "Undergraduate Degree (BA / BSc)",
            "Postgraduate Degree (MA / MSc / MBA)",
            "Doctorate (PhD)",
        ],
    },
}

CODE_TO_COUNTRY = {v["code"]: k for k, v in COUNTRY_DATA.items()}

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
        "terminate_if": [],
        "qc_expected": None,
        "image_url": "",
        "image_b64": "",
    },
    {
        "id": "Q2",
        "text": "In the past 3 months, have you added items to your cart on UrbanStyle but left without ordering?",
        "type": "radio",
        "options": ["Yes", "No", "I have not visited UrbanStyle"],
        "skip_logic": None,
        "terminate_if": [],
        "qc_expected": None,
        "image_url": "",
        "image_b64": "",
    },
    {
        "id": "Q3",
        "text": "What were the primary reasons you did not complete your purchase? (Select up to 3)",
        "type": "multiselect",
        "options": [
            "Unexpected delivery or shipping charges at checkout",
            "Uncertainty about sizing, fit, or fabric quality",
            "Estimated delivery time was too long",
            "Prices were too high compared to competitors",
            "Preferred payment method unavailable or failed",
            "Unclear return/exchange policy",
        ],
        "skip_logic": {"if": "Q2", "equals": "Yes"},
        "terminate_if": [],
        "qc_expected": None,
        "image_url": "",
        "image_b64": "",
    },
    {
        "id": "Q4",
        "text": "Compared to competitors, how would you rate UrbanStyle on overall value?",
        "type": "radio",
        "options": ["Much better", "Somewhat better", "About the same", "Somewhat worse", "Much worse"],
        "skip_logic": None,
        "terminate_if": [],
        "qc_expected": None,
        "image_url": "",
        "image_b64": "",
    },
    {
        "id": "Q5",
        "text": "Which incentive would most encourage you to complete an order left in your cart?",
        "type": "radio",
        "options": [
            "Free shipping with no minimum spend",
            "Instant 10-15% discount code",
            "Guaranteed express delivery",
            "Try & Buy / doorstep exchange",
        ],
        "skip_logic": None,
        "terminate_if": [],
        "qc_expected": None,
        "image_url": "",
        "image_b64": "",
    },
]

CHART_PALETTE = ["#0D9488", "#0F172A", "#F97316", "#0284C7", "#6366F1", "#14B8A6", "#FB923C"]

NAV_ORDER = [
    "My Projects",
    "Overview",
    "AI Brief Studio",
    "Survey & Logic Editor",
    "Survey & Link",
    "Data Analytics",
    "Executive Reports",
    "Settings",
]

BASE_APP_URL = "https://researchflowai-f8pqbsuj748jmxqkzyzpk6.streamlit.app"


# --- Helpers for Base64 Logo & Images ---
def encode_image_b64(uploaded_file) -> str:
    if not uploaded_file:
        return ""
    return base64.b64encode(uploaded_file.getvalue()).decode("utf-8")


def decode_image_b64(b64_str: str):
    if not b64_str:
        return None
    try:
        return base64.b64decode(b64_str)
    except Exception:
        return None


def get_survey_logo_b64(survey_rec: dict) -> str:
    if not survey_rec:
        return ""
    q_json = survey_rec.get("quotas_json") or {}
    if isinstance(q_json, dict) and q_json.get("client_logo_b64"):
        return q_json["client_logo_b64"]
    return ""


# --- Supabase Helper Functions ---
def get_user_profile(user_id):
    res = supabase.table("profiles").select("*").eq("id", user_id).execute()
    return res.data[0] if res.data else {"plan": "free", "full_name": "User", "company": ""}


def get_or_create_survey(project_id):
    res = supabase.table("surveys").select("*").eq("project_id", project_id).execute()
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


def safe_update_survey(sid, payload: dict):
    try:
        supabase.table("surveys").update(payload).eq("id", sid).execute()
        return True
    except Exception as e:
        st.error(f"Could not save to database (did you run the ALTER TABLE SQL?): {e}")
        return False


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


def render_page_nav(current_page):
    idx = NAV_ORDER.index(current_page)
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    st.divider()
    c_prev, c_mid, c_next = st.columns([1.3, 2.4, 1.3])
    with c_prev:
        if idx > 0:
            prev_page = NAV_ORDER[idx - 1]
            if st.button(f"← Back: {prev_page}", key=f"nav_prev_{idx}", use_container_width=True):
                st.session_state.nav_page = prev_page
                st.rerun()
    with c_mid:
        st.caption(f"Page **{idx + 1}** of **{len(NAV_ORDER)}** • {current_page}")
    with c_next:
        if idx < len(NAV_ORDER) - 1:
            next_page = NAV_ORDER[idx + 1]
            if st.button(f"Next: {next_page} →", key=f"nav_next_{idx}", use_container_width=True):
                st.session_state.nav_page = next_page
                st.rerun()


def _build_two_sheet_excel(project_name, title_label, full_df, data_cols, questions_list, mode="overall", banner_col=None):
    wb = Workbook()
    ws_idx = wb.active
    ws_idx.title = "Index"
    ws_tbl = wb.create_sheet("Tables")

    q_text_map = {str(q.get("id", "")): q.get("text", "") for q in (questions_list or [])}

    navy_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    teal_fill = PatternFill(start_color="0D9488", end_color="0D9488", fill_type="solid")
    zebra_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    white_bold = Font(color="FFFFFF", bold=True, size=11)
    title_font = Font(color="0F172A", bold=True, size=14)
    link_font = Font(color="0D9488", underline="single", bold=True, size=11)
    sub_font = Font(color="475569", italic=True, size=10)

    ws_idx["A1"] = f"{project_name} — {title_label}"
    ws_idx["A1"].font = title_font
    ws_idx["A2"] = "Click any Question below to jump directly to its table in the 'Tables' sheet."
    ws_idx["A2"].font = sub_font

    ws_idx["A4"] = "Q ID"
    ws_idx["B4"] = "Question / Statement (Click to Open)"
    ws_idx["C4"] = "Base (n)"
    for c in ["A4", "B4", "C4"]:
        ws_idx[c].fill = navy_fill
        ws_idx[c].font = white_bold
        ws_idx[c].alignment = Alignment(horizontal="center" if c != "B4" else "left")

    ws_idx.column_dimensions["A"].width = 12
    ws_idx.column_dimensions["B"].width = 65
    ws_idx.column_dimensions["C"].width = 14
    ws_tbl.column_dimensions["A"].width = 48

    overall_n = len(full_df)
    cur_row = 1
    idx_row = 5

    banner_vals = []
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if mode == "sig" and banner_col and banner_col in full_df.columns:
        banner_vals = [str(v) for v in full_df[banner_col].dropna().unique().tolist()[:10]]

    for col in data_cols:
        q_label = q_text_map.get(col, col)
        target_cell = f"'Tables'!A{cur_row}"

        if mode == "overall":
            series = full_df[col].fillna("No Answer").astype(str)
            base_n = overall_n
            base_label = f"Overall Base: n = {base_n}"
        else:
            series = full_df[col].dropna().astype(str)
            series = series[~series.str.lower().isin(["not applicable", "nan", "none", ""])]
            base_n = len(series)
            base_label = f"Statement Base (Answered): n = {base_n}"

        ws_idx.cell(row=idx_row, column=1, value=col).alignment = Alignment(horizontal="center")
        l_cell = ws_idx.cell(row=idx_row, column=2, value=q_label)
        l_cell.hyperlink = f"#{target_cell}"
        l_cell.font = link_font
        ws_idx.cell(row=idx_row, column=3, value=base_n).alignment = Alignment(horizontal="center")
        idx_row += 1

        ws_tbl.cell(row=cur_row, column=1, value=f"{col}: {q_label}").font = Font(bold=True, size=12, color="FFFFFF")
        max_col = max(3, len(banner_vals) + 2) if mode == "sig" and banner_vals else 3
        for ci in range(1, max_col + 1):
            ws_tbl.cell(row=cur_row, column=ci).fill = navy_fill
        cur_row += 1

        ws_tbl.cell(row=cur_row, column=1, value=base_label).font = sub_font
        back_cell = ws_tbl.cell(row=cur_row, column=max_col, value="↑ Back to Index")
        back_cell.hyperlink = "#'Index'!A1"
        back_cell.font = link_font
        back_cell.alignment = Alignment(horizontal="right")
        cur_row += 1

        if mode in ["overall", "statement"]:
            headers = ["Response Option", "Count (n)", "Percentage (%)"]
            for ci, h in enumerate(headers, start=1):
                cell = ws_tbl.cell(row=cur_row, column=ci, value=h)
                cell.fill = teal_fill
                cell.font = white_bold
                cell.alignment = Alignment(horizontal="center" if ci > 1 else "left")
            ws_tbl.column_dimensions["B"].width = 14
            ws_tbl.column_dimensions["C"].width = 16
            cur_row += 1

            counts = series.value_counts()
            for r_i, (opt, cnt) in enumerate(counts.items()):
                pct = round((cnt / base_n * 100), 1) if base_n > 0 else 0.0
                ws_tbl.cell(row=cur_row, column=1, value=str(opt))
                c_n = ws_tbl.cell(row=cur_row, column=2, value=int(cnt))
                c_p = ws_tbl.cell(row=cur_row, column=3, value=f"{pct}%")
                c_n.alignment = Alignment(horizontal="center")
                c_p.alignment = Alignment(horizontal="center")
                if r_i % 2 == 1:
                    for ci in range(1, 4):
                        ws_tbl.cell(row=cur_row, column=ci).fill = zebra_fill
                cur_row += 1

        elif mode == "sig" and banner_vals:
            ws_tbl.cell(row=cur_row, column=1, value="Response Option").fill = teal_fill
            ws_tbl.cell(row=cur_row, column=1).font = white_bold
            ws_tbl.cell(row=cur_row, column=2, value="Total").fill = teal_fill
            ws_tbl.cell(row=cur_row, column=2).font = white_bold
            ws_tbl.cell(row=cur_row, column=2).alignment = Alignment(horizontal="center")

            for bi, bval in enumerate(banner_vals):
                ltr = letters[bi]
                sub_df = full_df[full_df[banner_col].astype(str) == bval]
                sub_s = sub_df[col].dropna().astype(str)
                sub_s = sub_s[~sub_s.str.lower().isin(["not applicable", "nan", "none", ""])]
                c_hdr = ws_tbl.cell(row=cur_row, column=bi + 3, value=f"{bval} [{ltr}]\n(n={len(sub_s)})")
                c_hdr.fill = teal_fill
                c_hdr.font = white_bold
                c_hdr.alignment = Alignment(horizontal="center", wrap_text=True)
                ws_tbl.column_dimensions[ws_tbl.cell(row=cur_row, column=bi + 3).column_letter].width = 18
            cur_row += 1

            opts = series.value_counts().index.tolist()
            for r_i, opt in enumerate(opts):
                ws_tbl.cell(row=cur_row, column=1, value=str(opt))
                tot_cnt = int((series == opt).sum())
                tot_pct = round((tot_cnt / base_n * 100), 1) if base_n > 0 else 0.0
                ws_tbl.cell(row=cur_row, column=2, value=f"{tot_pct}%").alignment = Alignment(horizontal="center")

                props = {}
                for bval in banner_vals:
                    sub_df = full_df[full_df[banner_col].astype(str) == bval]
                    sub_s = sub_df[col].dropna().astype(str)
                    sub_s = sub_s[~sub_s.str.lower().isin(["not applicable", "nan", "none", ""])]
                    n_b = len(sub_s)
                    c_b = int((sub_s == opt).sum())
                    props[bval] = (c_b, n_b, (c_b / n_b) if n_b > 0 else 0.0)

                for bi, bval in enumerate(banner_vals):
                    c1, n1, p1 = props[bval]
                    sig_letters = []
                    if n1 > 0:
                        for bj, bval2 in enumerate(banner_vals):
                            if bi == bj:
                                continue
                            c2, n2, p2 = props[bval2]
                            if n2 > 0 and p1 > p2:
                                p_pool = (c1 + c2) / (n1 + n2)
                                denom = math.sqrt(max(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2), 1e-12))
                                z = (p1 - p2) / denom
                                if z >= 1.96:
                                    sig_letters.append(letters[bj])
                    val_str = f"{round(p1 * 100, 1)}%"
                    if sig_letters:
                        val_str += f" ({','.join(sig_letters)})"
                    cell_v = ws_tbl.cell(row=cur_row, column=bi + 3, value=val_str)
                    cell_v.alignment = Alignment(horizontal="center")
                    if sig_letters:
                        cell_v.font = Font(bold=True, color="0D9488")

                if r_i % 2 == 1:
                    for ci in range(1, max_col + 1):
                        ws_tbl.cell(row=cur_row, column=ci).fill = zebra_fill
                cur_row += 1

            ws_tbl.cell(
                row=cur_row, column=1,
                value="Significance: Uppercase letters (A, B, C...) indicate significantly higher at 95% confidence (z ≥ 1.96)."
            ).font = sub_font
            cur_row += 1

        cur_row += 2

    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return out.getvalue()


def build_editable_pptx(
    project_name,
    full_df,
    data_cols,
    questions_list,
    nat_n,
    intl_n,
    ai_summary_text="",
    logo_bytes=None,
    chart_type_map=None,
):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(15, 23, 42)
    TEAL = RGBColor(13, 148, 136)
    CORAL = RGBColor(249, 115, 22)
    SLATE = RGBColor(71, 85, 105)
    LIGHT_BG = RGBColor(244, 246, 249)
    WHITE = RGBColor(255, 255, 255)

    CHART_TYPES = {
        "Column Chart": XL_CHART_TYPE.COLUMN_CLUSTERED,
        "Bar Chart (Horizontal)": XL_CHART_TYPE.BAR_CLUSTERED,
        "Pie Chart": XL_CHART_TYPE.PIE,
        "Donut Chart": XL_CHART_TYPE.DOUGHNUT,
        "Line Graph": XL_CHART_TYPE.LINE_MARKERS,
        "Spider / Radar Chart": XL_CHART_TYPE.RADAR_FILLED,
    }
    cycle_order = list(CHART_TYPES.keys())
    q_text_map = {str(q.get("id", "")): q.get("text", "") for q in (questions_list or [])}

    def add_logo(slide, left=Inches(11.4), top=Inches(0.18), height=Inches(0.68)):
        if logo_bytes:
            try:
                slide.shapes.add_picture(io.BytesIO(logo_bytes), left, top, height=height)
            except Exception:
                pass

    # --- Slide 1: Cover Slide ---
    s1 = prs.slides.add_slide(blank)
    s1.background.fill.solid()
    s1.background.fill.fore_color.rgb = NAVY

    bar = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    add_logo(s1, left=Inches(10.6), top=Inches(0.65), height=Inches(1.1))

    tb = s1.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.0), Inches(2.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p_k = tf.paragraphs[0]
    p_k.text = "RESEARCHFLOW AI  •  EXECUTIVE REPORT"
    p_k.font.size = Pt(14)
    p_k.font.bold = True
    p_k.font.color.rgb = TEAL

    p_t = tf.add_paragraph()
    p_t.text = project_name
    p_t.font.size = Pt(46)
    p_t.font.bold = True
    p_t.font.color.rgb = WHITE
    p_t.space_before = Pt(12)

    p_sub = tf.add_paragraph()
    p_sub.text = f"Base: n = {len(full_df)}   |   🇮🇳 National: {nat_n}   |   🌍 International: {intl_n}"
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = RGBColor(203, 213, 225)
    p_sub.space_before = Pt(18)

    # --- Slide 2: AI Executive Summary ---
    if ai_summary_text:
        s2 = prs.slides.add_slide(blank)
        s2.background.fill.solid()
        s2.background.fill.fore_color.rgb = LIGHT_BG

        hdr = s2.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = NAVY
        hdr.line.fill.background()

        ht = s2.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(10.5), Inches(0.6))
        hp = ht.text_frame.paragraphs[0]
        hp.text = "Executive Summary & Key Insights"
        hp.font.size = Pt(24)
        hp.font.bold = True
        hp.font.color.rgb = WHITE

        add_logo(s2)

        body = s2.shapes.add_textbox(Inches(0.7), Inches(1.4), Inches(11.9), Inches(5.6))
        btf = body.text_frame
        btf.word_wrap = True
        for i, line in enumerate(ai_summary_text.splitlines()):
            line = line.strip()
            if not line:
                continue
            p = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
            p.text = line.replace("**", "")
            p.font.size = Pt(14)
            p.font.color.rgb = NAVY
            p.space_after = Pt(6)

    # --- Slide 3+: Question Charts (Diverse Chart Types) ---
    for idx, col in enumerate(data_cols):
        counts = full_df[col].fillna("No Answer").value_counts().reset_index()
        counts.columns = ["Response", "Count"]
        base_n = int(counts["Count"].sum())
        counts["Pct"] = (counts["Count"] / max(base_n, 1) * 100).round(1)
        top_ans = str(counts.iloc[0]["Response"])
        top_pct = float(counts.iloc[0]["Pct"])

        chosen_label = (
            chart_type_map.get(col)
            if chart_type_map and col in chart_type_map
            else cycle_order[idx % len(cycle_order)]
        )
        xl_type = CHART_TYPES.get(chosen_label, XL_CHART_TYPE.COLUMN_CLUSTERED)

        sl = prs.slides.add_slide(blank)
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = LIGHT_BG

        hdr = sl.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = NAVY
        hdr.line.fill.background()

        flag_badge = "🇮🇳 / 🌍" if (nat_n > 0 and intl_n > 0) else ("🇮🇳 India" if nat_n >= intl_n else "🌍 Intl")
        ht = sl.shapes.add_textbox(Inches(0.6), Inches(0.24), Inches(8.6), Inches(0.6))
        hp = ht.text_frame.paragraphs[0]
        hp.text = f"{col}  •  {chosen_label}"
        hp.font.size = Pt(22)
        hp.font.bold = True
        hp.font.color.rgb = WHITE

        bt = sl.shapes.add_textbox(Inches(8.5), Inches(0.32), Inches(2.7), Inches(0.45))
        bp = bt.text_frame.paragraphs[0]
        bp.text = f"{flag_badge} | n = {base_n}"
        bp.font.size = Pt(13)
        bp.font.bold = True
        bp.font.color.rgb = RGBColor(94, 234, 212)
        bp.alignment = PP_ALIGN.RIGHT

        add_logo(sl)

        full_q_txt = q_text_map.get(col, col)
        qt = sl.shapes.add_textbox(Inches(0.6), Inches(1.22), Inches(12.1), Inches(0.7))
        qtf = qt.text_frame
        qtf.word_wrap = True
        qp = qtf.paragraphs[0]
        qp.text = f"Q: {full_q_txt}"
        qp.font.size = Pt(15)
        qp.font.bold = True
        qp.font.color.rgb = SLATE

        chart_data = CategoryChartData()
        chart_data.categories = [str(x)[:36] for x in counts["Response"].tolist()]
        chart_data.add_series("Share (%)", counts["Pct"].tolist())

        chart_frame = sl.shapes.add_chart(
            xl_type,
            Inches(0.6), Inches(2.05), Inches(8.6), Inches(4.85),
            chart_data,
        )
        chart = chart_frame.chart
        chart.has_legend = chosen_label in ["Pie Chart", "Donut Chart", "Spider / Radar Chart"]

        try:
            plot = chart.plots[0]
            plot.has_data_labels = True
            data_labels = plot.data_labels
            data_labels.number_format = '0.0"%"'
            data_labels.font.size = Pt(10)
            data_labels.font.bold = True
        except Exception:
            pass

        if chosen_label in ["Column Chart", "Bar Chart (Horizontal)"]:
            try:
                chart.series[0].format.fill.solid()
                chart.series[0].format.fill.fore_color.rgb = TEAL
            except Exception:
                pass

        box = sl.shapes.add_shape(1, Inches(9.5), Inches(2.05), Inches(3.25), Inches(4.85))
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = TEAL
        box.line.width = Pt(2)

        it = sl.shapes.add_textbox(Inches(9.75), Inches(2.3), Inches(2.75), Inches(4.3))
        itf = it.text_frame
        itf.word_wrap = True

        p1 = itf.paragraphs[0]
        p1.text = "KEY INSIGHT"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = CORAL

        p2 = itf.add_paragraph()
        p2.text = f"{top_pct}%"
        p2.font.size = Pt(38)
        p2.font.bold = True
        p2.font.color.rgb = NAVY
        p2.space_before = Pt(8)

        p3 = itf.add_paragraph()
        p3.text = f"Top response: {top_ans}"
        p3.font.size = Pt(14)
        p3.font.bold = True
        p3.font.color.rgb = SLATE
        p3.space_before = Pt(8)

        p4 = itf.add_paragraph()
        sig_note = (
            "Strong majority consensus observed." if top_pct >= 50
            else "Plurality preference — monitor secondary options."
        )
        p4.text = f"Significance Note:\n{sig_note}\n\nBase: n = {base_n}\nTip: Right-click chart → Edit Data."
        p4.font.size = Pt(12)
        p4.font.color.rgb = SLATE
        p4.space_before = Pt(14)

    out = io.BytesIO()
    prs.save(out)
    out.seek(0)
    return out.getvalue()


# --- ONE-QUESTION-PER-PAGE SURVEY WITH LOGO + IMAGES + LOCALIZATION + TERMINATION + QC ---
def render_multipage_survey(questions, sid, lang_code="en", country_code=None, is_preview=False, logo_b64=""):
    if not questions:
        st.info("No questions configured for this survey yet.")
        return

    # Show Client Company Logo at the top of the survey
    logo_bytes = decode_image_b64(logo_b64)
    if logo_bytes:
        lc1, lc2, lc3 = st.columns([1.2, 1.6, 1.2])
        with lc2:
            st.image(logo_bytes, use_container_width=True)

    c_tag = (country_code or "default").upper()
    state_prefix = f"srv_{'prev' if is_preview else 'pub'}_{sid}_{lang_code}_{c_tag}"
    idx_key = f"{state_prefix}_idx"
    ans_key = f"{state_prefix}_ans"
    done_key = f"{state_prefix}_done"
    term_key = f"{state_prefix}_terminated"

    if idx_key not in st.session_state:
        st.session_state[idx_key] = -1  # -1 = Step 0 (Localized Country & Demographics)
    if ans_key not in st.session_state:
        st.session_state[ans_key] = {
            "_lang": lang_code,
            "_scope": "International" if (country_code and country_code.upper() != "IN") else "National (India)",
        }
    if done_key not in st.session_state:
        st.session_state[done_key] = False
    if term_key not in st.session_state:
        st.session_state[term_key] = False

    def should_skip(q_obj, answers_dict):
        skip = q_obj.get("skip_logic")
        if isinstance(skip, dict) and "if" in skip and "equals" in skip:
            return str(answers_dict.get(skip["if"], "")) != str(skip["equals"])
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
            st.session_state[idx_key] = -1
            st.session_state[ans_key] = {"_lang": lang_code}
            st.session_state[done_key] = False
            st.session_state[term_key] = False
            st.rerun()
        return

    if st.session_state[term_key]:
        st.markdown(
            """
            <div class="survey-card" style="text-align:center; border-top-color:#E11D48;">
                <div class="badge-paused">SCREENED OUT</div>
                <div class="survey-q-title" style="margin-top:14px;">Thank you for your time</div>
                <p style="color:#475569;">Based on your response, you do not qualify for the remainder of this survey.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Start Another Response", key=f"{state_prefix}_restart_term"):
            st.session_state[idx_key] = -1
            st.session_state[ans_key] = {"_lang": lang_code}
            st.session_state[done_key] = False
            st.session_state[term_key] = False
            st.rerun()
        return

    total_q = len(questions)
    cur_idx = st.session_state[idx_key]

    # --- STEP 0: CASCADING COUNTRY / STATE / CITY / CURRENCY / EDUCATION ---
    if cur_idx == -1:
        st.progress(1 / (total_q + 1))
        st.caption(f"Step **1** of **{total_q + 1}** • Location & Demographics • Language: **{SUPPORTED_LANGS.get(lang_code, lang_code)}**")

        st.markdown(
            """
            <div class="survey-card">
                <div class="survey-step-badge">Location & Demographics</div>
                <div class="survey-q-title">Select your country to localize cities, currency & education</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        country_list = list(COUNTRY_DATA.keys())
        default_idx = 0
        if country_code and country_code.upper() in CODE_TO_COUNTRY:
            matched_name = CODE_TO_COUNTRY[country_code.upper()]
            default_idx = country_list.index(matched_name)
        elif st.session_state[ans_key].get("Country") in country_list:
            default_idx = country_list.index(st.session_state[ans_key]["Country"])

        selected_country = st.selectbox("Country", options=country_list, index=default_idx, key=f"{state_prefix}_country")
        c_info = COUNTRY_DATA[selected_country]
        st.caption(f"Currency automatically applied: **{c_info['currency_code']} ({c_info['currency_symbol']})**")

        col1, col2 = st.columns(2)
        with col1:
            selected_state = st.selectbox(
                "State / Region",
                options=list(c_info["states_cities"].keys()),
                key=f"{state_prefix}_state_{selected_country}",
            )
        with col2:
            selected_city = st.selectbox(
                "City",
                options=c_info["states_cities"][selected_state],
                key=f"{state_prefix}_city_{selected_country}_{selected_state}",
            )

        selected_income = st.selectbox(
            f"Annual Household Income ({c_info['currency_code']})",
            options=c_info["income_brackets"],
            key=f"{state_prefix}_income_{selected_country}",
        )
        selected_education = st.selectbox(
            "Highest Level of Education",
            options=c_info["education_levels"],
            key=f"{state_prefix}_edu_{selected_country}",
        )

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        _, nav_r = st.columns([3.2, 1.4])
        with nav_r:
            if st.button("Continue →", key=f"{state_prefix}_demo_next", use_container_width=True):
                st.session_state[ans_key]["Country"] = selected_country
                st.session_state[ans_key]["State"] = selected_state
                st.session_state[ans_key]["City"] = selected_city
                st.session_state[ans_key]["Currency"] = c_info["currency_code"]
                st.session_state[ans_key]["Income"] = selected_income
                st.session_state[ans_key]["Education"] = selected_education
                st.session_state[ans_key]["_scope"] = "National (India)" if selected_country == "India" else "International"
                st.session_state[idx_key] = 0
                st.rerun()
        return

    # --- QUESTIONS 1..N ---
    cur_idx = max(0, min(cur_idx, total_q - 1))
    q = questions[cur_idx]

    q_id = str(q.get("id", f"Q{cur_idx + 1}"))
    q_text = q.get("text", q_id)
    q_type = str(q.get("type", "text")).lower()
    options = q.get("options") or []

    st.progress((cur_idx + 2) / (total_q + 1))
    st.caption(
        f"Question **{cur_idx + 1}** of **{total_q}** • "
        f"Country: **{st.session_state[ans_key].get('Country', 'Global')}** • "
        f"Language: **{SUPPORTED_LANGS.get(lang_code, lang_code)}**"
    )

    st.markdown(
        f"""
        <div class="survey-card">
            <div class="survey-step-badge">{q_id}</div>
            <div class="survey-q-title">{q_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Render Question Image / Clipart if provided
    q_img_b64 = q.get("image_b64") or ""
    q_img_url = (q.get("image_url") or "").strip()
    if q_img_b64:
        img_bytes = decode_image_b64(q_img_b64)
        if img_bytes:
            st.image(img_bytes, use_container_width=True)
    elif q_img_url:
        st.image(q_img_url, use_container_width=True)

    existing_val = st.session_state[ans_key].get(q_id)
    widget_key = f"{state_prefix}_w_{q_id}_{cur_idx}"

    if q_type in ["radio", "single_choice", "single"] and options:
        default_i = options.index(existing_val) if existing_val in options else 0
        current_val = st.radio("Select one:", options, index=default_i, key=widget_key, label_visibility="collapsed")
    elif q_type in ["selectbox", "dropdown"] and options:
        default_i = options.index(existing_val) if existing_val in options else 0
        current_val = st.selectbox("Select one:", options, index=default_i, key=widget_key, label_visibility="collapsed")
    elif q_type in ["multiselect", "multiple_choice", "multi"] and options:
        default_list = (
            [x.strip() for x in existing_val.split(",") if x.strip() in options]
            if isinstance(existing_val, str) and existing_val
            else []
        )
        selected = st.multiselect("Select one or more:", options, default=default_list, key=widget_key, label_visibility="collapsed")
        current_val = ", ".join(selected)
    else:
        current_val = st.text_input("Your answer:", value=existing_val if isinstance(existing_val, str) else "", key=widget_key, label_visibility="collapsed")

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
        return pi

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    nav_l, _, nav_r = st.columns([1.2, 2, 1.4])

    with nav_l:
        if st.button("← Back", key=f"{state_prefix}_back_{cur_idx}", use_container_width=True):
            st.session_state[ans_key][q_id] = current_val
            st.session_state[idx_key] = find_prev_idx(cur_idx, st.session_state[ans_key])
            st.rerun()

    with nav_r:
        temp_answers = dict(st.session_state[ans_key])
        temp_answers[q_id] = current_val

        # --- QC Flag Check ---
        if q.get("qc_expected"):
            passed = str(current_val).strip().lower() == str(q["qc_expected"]).strip().lower()
            temp_answers["_qc_status"] = "PASS" if passed else "FAIL"
            if not passed:
                temp_answers["_qc_failed_on"] = q_id

        # --- Termination Logic Check ---
        term_list = [str(x).strip().lower() for x in (q.get("terminate_if") or [])]
        is_terminated = False
        if term_list and isinstance(current_val, str):
            selected_vals = [x.strip().lower() for x in current_val.split(",")]
            is_terminated = any(val in term_list for val in selected_vals)

        if is_terminated:
            if st.button("Continue →", key=f"{state_prefix}_term_{cur_idx}", use_container_width=True):
                temp_answers["_status"] = "Terminated"
                temp_answers["_terminated_at"] = q_id
                if not is_preview:
                    try:
                        supabase.table("responses").insert({
                            "survey_id": sid,
                            "answers_json": temp_answers,
                        }).execute()
                    except Exception:
                        pass
                st.session_state[term_key] = True
                st.rerun()
            return

        next_idx = find_next_idx(cur_idx, temp_answers)

        if next_idx < total_q:
            if st.button("Continue →", key=f"{state_prefix}_next_{cur_idx}", use_container_width=True):
                st.session_state[ans_key] = temp_answers
                st.session_state[idx_key] = next_idx
                st.rerun()
        else:
            if st.button("Submit Survey ✓", key=f"{state_prefix}_submit_{cur_idx}", use_container_width=True):
                if is_preview:
                    st.success("Preview completed! (Preview answers are not saved.)")
                    st.session_state[done_key] = True
                    st.rerun()
                else:
                    try:
                        temp_answers["_status"] = "Completed"
                        temp_answers.setdefault("_qc_status", "PASS")
                        supabase.table("responses").insert({
                            "survey_id": sid,
                            "answers_json": temp_answers,
                        }).execute()
                        st.session_state[done_key] = True
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not save response: {e}")


# =========================================================
# ROUTING: PUBLIC SURVEY LINK (?survey_id=<uuid>&lang=<code>&country=<ISO>)
# =========================================================
public_survey_id = st.query_params.get("survey_id")
public_lang = st.query_params.get("lang", "en")
public_country = st.query_params.get("country", None)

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
        elif survey_rec.get("is_live") is False:
            st.markdown(
                """
                <div class="survey-card" style="text-align:center; border-top-color:#E11D48;">
                    <div class="badge-paused">SURVEY PAUSED</div>
                    <div class="survey-q-title" style="margin-top:14px;">This survey is currently closed</div>
                    <p style="color:#475569;">The researcher has temporarily paused data collection. Please check back later.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            translations = survey_rec.get("translations_json") or {}
            q_list = translations.get(public_lang) or survey_rec.get("questions_json") or DEFAULT_QUESTIONS
            saved_logo_b64 = get_survey_logo_b64(survey_rec)
            render_multipage_survey(
                q_list,
                public_survey_id,
                lang_code=public_lang,
                country_code=public_country,
                is_preview=False,
                logo_b64=saved_logo_b64,
            )
    st.stop()


# =========================================================
# SAAS AUTH SCREEN
# =========================================================
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    _, mid, _ = st.columns([1, 1.5, 1])
    with mid:
        st.markdown(
            """
            <div style="background:linear-gradient(125deg,#0F172A,#134E4A 60%,#0D9488);border-radius:18px;padding:34px;text-align:center;color:#fff;margin:28px 0 18px 0;">
                <div style="font-size:11px;font-weight:800;letter-spacing:0.12em;color:#5EEAD4;text-transform:uppercase;">Global Market Research SaaS</div>
                <div style="font-size:34px;font-weight:800;margin:8px 0;">ResearchFlow AI</div>
                <div style="font-size:14px;color:#CBD5E1;">AI Briefs • Multi-Language Links • Quotas • Executive Analytics</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        tab_in, tab_up = st.tabs(["Sign In", "Create Account"])
        with tab_in:
            email = st.text_input("Work Email", key="in_email")
            pwd = st.text_input("Password", type="password", key="in_pwd")
            if st.button("Sign In →", use_container_width=True):
                try:
                    res = supabase.auth.sign_in_with_password({"email": email, "password": pwd})
                    st.session_state.user = res.user
                    st.rerun()
                except Exception as e:
                    st.error(f"Login failed: {e}")

        with tab_up:
            full_name = st.text_input("Full Name", key="up_name")
            company = st.text_input("Company / Brand Name", key="up_company")
            email_up = st.text_input("Work Email", key="up_email")
            pwd_up = st.text_input("Password (min 6 chars)", type="password", key="up_pwd")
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
# LOGGED-IN WORKSPACE
# =========================================================
user_id = st.session_state.user.id
profile = get_user_profile(user_id)
plan = profile.get("plan", "free")

user_email = (getattr(st.session_state.user, "email", "") or profile.get("email", "")).lower()
if user_email in [e.lower() for e in OWNER_EMAILS]:
    plan = "owner"
limits = PLAN_LIMITS.get(plan, PLAN_LIMITS["free"])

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

if "nav_page" not in st.session_state:
    st.session_state.nav_page = "My Projects"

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
        NAV_ORDER,
        index=NAV_ORDER.index(st.session_state.nav_page),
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
                Active: <b style="color:#5EEAD4;">{proj_label}</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    if st.button("Sign Out", use_container_width=True):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass
        st.session_state.clear()
        st.rerun()

t_left, t_right = st.columns([4, 1])
with t_left:
    st.markdown(f'<div class="crumb">Workspace / {selected_page}</div>', unsafe_allow_html=True)
with t_right:
    if st.button("+ Create Survey"):
        st.session_state.nav_page = "My Projects"
        st.rerun()


# =========================================================
# PAGE 0: MY PROJECTS
# =========================================================
if selected_page == "My Projects" or active_project is None:
    st.markdown('<div class="page-heading">My Surveys & Projects</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-desc">Manage all your live and paused studies • <b>{limits["label"]}</b></div>',
        unsafe_allow_html=True,
    )

    live_count = 0
    paused_count = 0
    proj_stats = []
    for p in user_projects:
        sr = get_or_create_survey(p["id"])
        rdf = load_responses_df(sr["id"])
        is_lv = sr.get("is_live", True)
        if is_lv:
            live_count += 1
        else:
            paused_count += 1
        proj_stats.append((p, sr, len(rdf)))

    left_col, right_col = st.columns([1.05, 2.5], gap="large")
    with left_col:
        st.markdown(
            f"""
            <div class="zoho-stat-card">
                <div class="zoho-big-num">{len(user_projects)}</div>
                <div class="zoho-big-lbl">Surveys</div>
                <div class="zoho-sub-row"><span class="zoho-sub-num">{live_count}</span> LIVE</div>
                <div class="zoho-sub-row"><span class="zoho-sub-num muted">{paused_count}</span> PAUSED</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("➕ Create New Survey", expanded=(len(user_projects) == 0)):
            if len(user_projects) >= limits["max_projects"]:
                st.warning(
                    f"Free Trial limit reached ({limits['max_projects']} projects used). "
                    "Upgrade to Weekly, Monthly, or Yearly plan to create more surveys."
                )
                if st.button("💳 View Weekly / Monthly / Yearly Plans", use_container_width=True):
                    st.session_state.nav_page = "Settings"
                    st.rerun()
            else:
                p_name = st.text_input("Survey / Project Name")
                p_desc = st.text_input("Short Objective (optional)")
                if st.button("Create Survey", use_container_width=True):
                    if p_name.strip():
                        proj = (
                            supabase.table("projects")
                            .insert({"user_id": user_id, "name": p_name.strip(), "description": p_desc.strip()})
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
                        st.rerun()

    with right_col:
        for p, sr, r_cnt in proj_stats:
            is_lv = sr.get("is_live", True)
            badge = '<span class="badge-live">● LIVE</span>' if is_lv else '<span class="badge-paused">● PAUSED</span>'
            with st.container(border=True):
                rc1, rc2, rc3 = st.columns([3.2, 1.1, 1.0])
                rc1.markdown(
                    f"**{p['name']}** &nbsp; {badge}  \n"
                    f"<span style='color:#64748B;font-size:13px'>{p.get('description') or 'Market research survey'}</span>",
                    unsafe_allow_html=True,
                )
                rc2.markdown(f"<div style='text-align:center;'><b style='font-size:20px;color:#0F172A;'>{r_cnt}</b><br><span style='font-size:11px;color:#64748B;'>Responses</span></div>", unsafe_allow_html=True)
                if rc3.button("Open →", key=f"open_{p['id']}", use_container_width=True):
                    st.session_state.active_project_id = p["id"]
                    st.session_state.nav_page = "Overview"
                    st.rerun()

    render_page_nav("My Projects")
    st.stop()


# Load active project's survey & responses
active_survey = get_or_create_survey(active_project["id"])
survey_id = active_survey["id"]
active_questions = active_survey.get("questions_json") or DEFAULT_QUESTIONS
is_survey_live = active_survey.get("is_live", True)
translations_map = active_survey.get("translations_json") or {}
saved_logo_b64 = get_survey_logo_b64(active_survey)
df = load_responses_df(survey_id)

total_n = len(df) if not df.empty else 0
q_count = len(active_questions)
cols = [c for c in (list(df.columns) if not df.empty else []) if not c.startswith("_")]
completeness = (
    round((df[cols].notna().sum().sum() / (total_n * len(cols))) * 100, 1)
    if total_n > 0 and len(cols) > 0
    else 0
)

nat_count = 0
intl_count = 0
if not df.empty and "_scope" in df.columns:
    nat_count = int((df["_scope"] == "National (India)").sum())
    intl_count = int((df["_scope"] == "International").sum())
elif total_n > 0:
    nat_count = total_n


# =========================================================
# PAGE 1: OVERVIEW
# =========================================================
if selected_page == "Overview":
    status_badge = '<span class="badge-live">● LIVE</span>' if is_survey_live else '<span class="badge-paused">● PAUSED</span>'
    st.markdown(
        f'<div class="page-heading">{active_project["name"]} &nbsp; {status_badge}</div>'
        f'<div class="page-desc">Global survey overview, national vs. international reach, and quick workflow actions.</div>',
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4, gap="large")
    k1.markdown(f'<div class="kpi-card"><div class="kpi-lbl">Total Responses</div><div class="kpi-val">{total_n}</div><div class="kpi-note">Live Supabase Sync</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-card sky"><div class="kpi-lbl">National (India)</div><div class="kpi-val">{nat_count}</div><div class="kpi-note">Domestic Reach</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-card coral"><div class="kpi-lbl">International</div><div class="kpi-val">{intl_count}</div><div class="kpi-note">Global Reach</div></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="kpi-card navy"><div class="kpi-lbl">Languages Live</div><div class="kpi-val">{len(translations_map) + 1}</div><div class="kpi-note">EN + {len(translations_map)} Translated</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    ov_l, ov_r = st.columns([1.4, 1], gap="large")

    with ov_l:
        st.subheader("National vs. International Distribution")
        geo_df = pd.DataFrame({
            "Segment": ["National (India)", "International"],
            "Responses": [nat_count, intl_count],
        })
        fig_geo = px.pie(geo_df, names="Segment", values="Responses", hole=0.5, color_discrete_sequence=["#0D9488", "#F97316"])
        fig_geo.update_layout(height=280, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_geo, use_container_width=True)

    with ov_r:
        st.subheader("Quick Controls")
        if is_survey_live:
            if st.button("⏸ Pause Survey Immediately", use_container_width=True):
                safe_update_survey(survey_id, {"is_live": False})
                st.rerun()
        else:
            if st.button("▶ Start / Go Live Now", use_container_width=True):
                safe_update_survey(survey_id, {"is_live": True})
                st.rerun()
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("✏️ Edit Questions, Images & Logic", use_container_width=True):
            st.session_state.nav_page = "Survey & Logic Editor"
            st.rerun()
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("🌍 Multi-Language & Country Links", use_container_width=True):
            st.session_state.nav_page = "Survey & Link"
            st.rerun()

    render_page_nav("Overview")


# =========================================================
# PAGE 2: AI BRIEF STUDIO
# =========================================================
elif selected_page == "AI Brief Studio":
    st.markdown(
        '<div class="page-heading">AI Questionnaire Generator</div>'
        '<div class="page-desc">Generate questions from your brief, then customize every question, image & skip logic in the Editor.</div>',
        unsafe_allow_html=True,
    )

    brief = st.text_area(
        "Research problem, objectives, and target audience:",
        placeholder="Example: Understand online cart abandonment, sizing concerns, and shipping incentives among UrbanStyle shoppers.",
        height=140,
    )

    btn1, btn2 = st.columns(2)
    with btn1:
        gen_clicked = st.button("✨ Generate Questionnaire")
    with btn2:
        if st.button("⚡ Load UrbanStyle Template"):
            st.session_state.generated_questions = DEFAULT_QUESTIONS
            st.success("Template loaded!")

    if gen_clicked:
        if not brief.strip():
            st.warning("Please enter a research brief first.")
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
                    st.success("Questionnaire generated! Save it to edit or launch.")
                except Exception as e:
                    st.error(f"API error: {e}")

    if "generated_questions" in st.session_state:
        gq = st.session_state.generated_questions
        st.json(gq)
        if st.button("💾 Save & Open in Question / Logic Editor →"):
            safe_update_survey(survey_id, {"questions_json": gq})
            st.session_state.nav_page = "Survey & Logic Editor"
            st.rerun()

    render_page_nav("AI Brief Studio")


# =========================================================
# PAGE 3: SURVEY & LOGIC EDITOR (WITH LOGO, IMAGES, TERMINATION & QC)
# =========================================================
elif selected_page == "Survey & Logic Editor":
    st.markdown(
        '<div class="page-heading">Survey, Images & Logic Editor</div>'
        '<div class="page-desc">Upload your company logo, add product images/cliparts to any question, and configure skip logic, termination rules & QC checks.</div>',
        unsafe_allow_html=True,
    )

    # --- Client Company Logo Upload (saved inside quotas_json) ---
    with st.expander("🏢 Client Company Logo (Shown on Live Survey Link & PPTX Deck)", expanded=False):
        if saved_logo_b64:
            st.image(decode_image_b64(saved_logo_b64), width=180, caption="Current Saved Logo")
        up_logo = st.file_uploader(
            "Upload Company Logo (PNG / JPG):",
            type=["png", "jpg", "jpeg"],
            key=f"ed_logo_up_{survey_id}",
        )
        lc_a, lc_b = st.columns([1.2, 2.8])
        with lc_a:
            if st.button("💾 Save Logo Live", key=f"ed_logo_save_{survey_id}"):
                if up_logo:
                    q_meta = dict(active_survey.get("quotas_json") or {})
                    q_meta["client_logo_b64"] = encode_image_b64(up_logo)
                    if safe_update_survey(survey_id, {"quotas_json": q_meta}):
                        st.success("Company logo saved! It will appear on your live survey link and PPTX deck.")
                        st.rerun()
                else:
                    st.warning("Please upload a logo image first.")
        with lc_b:
            if saved_logo_b64 and st.button("🗑️ Remove Logo", key=f"ed_logo_rm_{survey_id}"):
                q_meta = dict(active_survey.get("quotas_json") or {})
                q_meta.pop("client_logo_b64", None)
                safe_update_survey(survey_id, {"quotas_json": q_meta})
                st.rerun()

    if "editor_questions" not in st.session_state or st.session_state.get("editor_survey_id") != survey_id:
        st.session_state.editor_questions = json.loads(json.dumps(active_questions))
        st.session_state.editor_survey_id = survey_id

    eq = st.session_state.editor_questions

    for i, q in enumerate(eq):
        with st.expander(f"{q.get('id', f'Q{i+1}')}: {q.get('text', '')[:70]}", expanded=(i == 0)):
            c_id, c_type = st.columns([1, 2])
            q["id"] = c_id.text_input("Question ID", value=q.get("id", f"Q{i+1}"), key=f"ed_id_{i}")
            types_list = ["radio", "selectbox", "multiselect", "text"]
            cur_t = q.get("type", "radio")
            q["type"] = c_type.selectbox(
                "Question Type",
                types_list,
                index=types_list.index(cur_t) if cur_t in types_list else 0,
                key=f"ed_type_{i}",
            )
            q["text"] = st.text_area("Question Text", value=q.get("text", ""), height=70, key=f"ed_txt_{i}")
            if q["type"] != "text":
                opts_str = "\n".join(q.get("options") or [])
                new_opts = st.text_area("Options (one per line)", value=opts_str, height=110, key=f"ed_opt_{i}")
                q["options"] = [line.strip() for line in new_opts.splitlines() if line.strip()]
            else:
                q["options"] = []

            # --- Question Image / Clipart ---
            st.markdown("**🖼️ Question Image / Clipart (Flipkart / Amazon feature image, etc.)**")
            img_c1, img_c2 = st.columns(2)
            q["image_url"] = img_c1.text_input(
                "Image URL (optional):",
                value=q.get("image_url") or "",
                key=f"ed_img_url_{i}",
                placeholder="https://...",
            )
            up_q_img = img_c2.file_uploader(
                "Or Upload Image / Clipart:",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"ed_img_file_{i}",
            )
            if up_q_img is not None:
                q["image_b64"] = encode_image_b64(up_q_img)
            if q.get("image_b64"):
                st.image(decode_image_b64(q["image_b64"]), width=220, caption="Uploaded Question Image")
                if st.button("Remove Uploaded Image", key=f"ed_img_rm_{i}"):
                    q["image_b64"] = ""
                    st.rerun()
            elif (q.get("image_url") or "").strip():
                st.image(q["image_url"].strip(), width=220, caption="Image URL Preview")

            cur_skip = q.get("skip_logic") or {}
            sl_c1, sl_c2 = st.columns(2)
            skip_if = sl_c1.text_input(
                "Show ONLY if Question ID equals... (blank = always show)",
                value=cur_skip.get("if", "") if isinstance(cur_skip, dict) else "",
                key=f"ed_sl_if_{i}",
            )
            skip_eq = sl_c2.text_input(
                "Expected Answer Value",
                value=cur_skip.get("equals", "") if isinstance(cur_skip, dict) else "",
                key=f"ed_sl_eq_{i}",
            )
            if skip_if.strip() and skip_eq.strip():
                q["skip_logic"] = {"if": skip_if.strip(), "equals": skip_eq.strip()}
            else:
                q["skip_logic"] = None

            st.markdown("**🚫 Termination & ✅ Quality Control (QC)**")
            t_col1, t_col2 = st.columns(2)
            term_val = t_col1.text_input(
                "Terminate survey if answer equals (comma-separated for multiple):",
                value=", ".join(q.get("terminate_if") or []),
                key=f"ed_term_{i}",
                help="Example: I have not visited UrbanStyle, Under 18",
            )
            q["terminate_if"] = [x.strip() for x in term_val.split(",") if x.strip()]

            qc_expected = t_col2.text_input(
                "QC Question expected answer (blank = not a QC question):",
                value=q.get("qc_expected") or "",
                key=f"ed_qc_{i}",
                help="If a respondent picks anything else, they are flagged as QC Fail in raw data.",
            )
            q["qc_expected"] = qc_expected.strip() or None

            if st.button("🗑️ Delete Question", key=f"ed_del_{i}"):
                eq.pop(i)
                st.rerun()

    a_col, qc_col, s_col = st.columns(3)
    with a_col:
        if st.button("➕ Add New Question", use_container_width=True):
            eq.append({
                "id": f"Q{len(eq) + 1}",
                "text": "New question text...",
                "type": "radio",
                "options": ["Option 1", "Option 2"],
                "skip_logic": None,
                "terminate_if": [],
                "qc_expected": None,
                "image_url": "",
                "image_b64": "",
            })
            st.rerun()
    with qc_col:
        if st.button("🛡️ + Insert QC Check", use_container_width=True):
            eq.append({
                "id": f"QC{len(eq) + 1}",
                "text": "Quality Check: Please select 'Strongly Agree' to confirm you are reading carefully.",
                "type": "radio",
                "options": ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"],
                "skip_logic": None,
                "terminate_if": [],
                "qc_expected": "Strongly Agree",
                "image_url": "",
                "image_b64": "",
            })
            st.rerun()
    with s_col:
        if st.button("💾 Save All Changes Live", use_container_width=True):
            if safe_update_survey(survey_id, {"questions_json": eq}):
                st.success("All questions, images, skip-logic, termination & QC changes saved live!")
                st.rerun()

    render_page_nav("Survey & Logic Editor")


# =========================================================
# PAGE 4: SURVEY & LINK
# =========================================================
elif selected_page == "Survey & Link":
    st.markdown(
        '<div class="page-heading">Survey Launch, Countries & Quotas</div>'
        '<div class="page-desc">Start/stop your survey, generate Master English & Country-Specific links (auto-localized cities/currency/education), and set quotas.</div>',
        unsafe_allow_html=True,
    )

    tab_live, tab_lang, tab_quota, tab_prev = st.tabs(
        ["🚀 Launch & Start/Stop", "🌍 Country & Language Links", "🎯 Demographic Quotas", "👀 1-per-Page Preview"]
    )

    with tab_live:
        st.subheader("Survey Status Control")
        if is_survey_live:
            st.success("🟢 This survey is currently **LIVE** and accepting responses.")
            if st.button("⏸ Stop / Pause Survey Now"):
                safe_update_survey(survey_id, {"is_live": False})
                st.rerun()
        else:
            st.error("🔴 This survey is currently **PAUSED**. Respondents cannot submit answers.")
            if st.button("▶ Start / Put Survey Live"):
                safe_update_survey(survey_id, {"is_live": True})
                st.rerun()

        st.divider()
        base_url = f"{BASE_APP_URL}/?survey_id={survey_id}"
        st.write("**Primary Survey Link (English):**")
        st.code(base_url, language="text")

    with tab_lang:
        st.subheader("🔗 Generate English & Country-Specific Links")
        st.caption("Each country link automatically switches the survey's States, Cities, Currency, Income Brackets, and Education System.")

        selected_countries = st.multiselect(
            "Select Target Countries for this Study",
            options=list(COUNTRY_DATA.keys()),
            default=["India", "South Korea"],
            key=f"country_gen_{survey_id}",
        )

        if st.button("Generate English & Country Links", type="primary"):
            english_link = f"{BASE_APP_URL}/?survey_id={survey_id}&lang=en"
            st.success("Links generated successfully!")
            st.markdown("**Master English Link:**")
            st.code(english_link, language="text")

            if selected_countries:
                st.markdown("**Country-Specific Links:**")
                lines = []
                for country in selected_countries:
                    code = COUNTRY_DATA[country]["code"]
                    c_link = f"{BASE_APP_URL}/?survey_id={survey_id}&country={code}"
                    lines.append(f"{country} : {c_link}")
                st.code("\n".join(lines), language="text")

        st.divider()

        st.subheader("Translate Survey Text Worldwide")
        target_lang = st.selectbox(
            "Select Target Language / Sub-Language:",
            [k for k in SUPPORTED_LANGS.keys() if k != "en"],
            format_func=lambda k: f"{SUPPORTED_LANGS[k]} ({k})",
        )
        if st.button(f"✨ Auto-Translate Survey to {SUPPORTED_LANGS[target_lang]}"):
            with st.spinner(f"Translating into {SUPPORTED_LANGS[target_lang]}..."):
                try:
                    t_prompt = f"""
                    Translate the 'text' and every item in 'options' of this JSON survey array into {SUPPORTED_LANGS[target_lang]}.
                    Keep 'id', 'type', 'skip_logic', 'terminate_if', 'qc_expected', 'image_url', and 'image_b64' keys untouched. Return ONLY the valid JSON array.

                    {json.dumps(active_questions)}
                    """
                    translated_q = call_gemini_json(t_prompt)
                    translations_map[target_lang] = translated_q
                    safe_update_survey(survey_id, {"translations_json": translations_map})
                    st.success(f"Translated to {SUPPORTED_LANGS[target_lang]} and saved!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Translation error: {e}")

        st.divider()
        st.write("**Active Language Links & Downloadable Translation Files:**")
        en_url = f"{BASE_APP_URL}/?survey_id={survey_id}&lang=en"
        with st.container(border=True):
            lc1, lc2 = st.columns([3, 1])
            lc1.markdown(f"**English (Global)**  \n`{en_url}`")
            lc2.download_button(
                "📥 JSON",
                data=json.dumps(active_questions, indent=2, ensure_ascii=False),
                file_name="survey_en.json",
                mime="application/json",
                key="dl_en",
            )

        for lcode, lquestions in translations_map.items():
            lurl = f"{BASE_APP_URL}/?survey_id={survey_id}&lang={lcode}"
            with st.container(border=True):
                lc1, lc2 = st.columns([3, 1])
                lc1.markdown(f"**{SUPPORTED_LANGS.get(lcode, lcode)}**  \n`{lurl}`")
                lc2.download_button(
                    "📥 JSON",
                    data=json.dumps(lquestions, indent=2, ensure_ascii=False),
                    file_name=f"survey_{lcode}.json",
                    mime="application/json",
                    key=f"dl_{lcode}",
                )

    with tab_quota:
        st.subheader("Demographic & Regional Quotas")
        st.caption("Set targets by Gender, Country, Tier, Age Group, etc.")
        existing_quotas = dict(active_survey.get("quotas_json") or {})
        default_q_rows = existing_quotas.get("rows") if existing_quotas.get("rows") else [
            {"Dimension": "Scope", "Segment": "National (India)", "Target": 60},
            {"Dimension": "Scope", "Segment": "International", "Target": 40},
            {"Dimension": "Gender", "Segment": "Female", "Target": 50},
            {"Dimension": "Gender", "Segment": "Male", "Target": 50},
            {"Dimension": "Tier", "Segment": "Tier 1 Cities", "Target": 50},
            {"Dimension": "Age", "Segment": "18-34", "Target": 60},
        ]
        edited_q = st.data_editor(pd.DataFrame(default_q_rows), num_rows="dynamic", use_container_width=True)
        if st.button("💾 Save Demographic Quotas"):
            existing_quotas["rows"] = edited_q.to_dict(orient="records")
            safe_update_survey(survey_id, {"quotas_json": existing_quotas})
            st.success("Demographic quotas saved!")

        st.divider()
        st.write(f"**National (India):** {nat_count} responses | **International:** {intl_count} responses")

    with tab_prev:
        pv1, pv2 = st.columns(2)
        p_lang = pv1.selectbox("Preview Language:", ["en"] + list(translations_map.keys()), format_func=lambda k: SUPPORTED_LANGS.get(k, k))
        p_country = pv2.selectbox("Preview Country Localization:", list(COUNTRY_DATA.keys()), index=0)
        prev_qs = translations_map.get(p_lang, active_questions) if p_lang != "en" else active_questions
        render_multipage_survey(
            prev_qs,
            survey_id,
            lang_code=p_lang,
            country_code=COUNTRY_DATA[p_country]["code"],
            is_preview=True,
            logo_b64=saved_logo_b64,
        )

    render_page_nav("Survey & Link")


# =========================================================
# PAGE 5 & 6: DATA ANALYTICS, OS, CLUSTER, RAW DATA EDITOR & EXPORTS
# =========================================================
elif selected_page in ["Data Analytics", "Executive Reports"]:
    title_txt = "Data Analytics & Raw Data Studio" if selected_page == "Data Analytics" else "Executive Reports & Exports"
    st.markdown(f'<div class="page-heading">{title_txt}</div><div class="page-desc">Project: <b>{active_project["name"]}</b> • Stored privately in-app (no Google Sheet needed)</div>', unsafe_allow_html=True)

    raw_res = supabase.table("responses").select("id, answers_json, submitted_at").eq("survey_id", survey_id).order("submitted_at", desc=True).execute()
    raw_records = raw_res.data or []

    if raw_records:
        df_rows = []
        for r in raw_records:
            row = dict(r.get("answers_json") or {})
            row["_row_id"] = r["id"]
            row["_submitted_at"] = str(r.get("submitted_at", ""))[:19].replace("T", " ")
            df_rows.append(row)
        full_df = pd.DataFrame(df_rows)
        data_cols = [c for c in full_df.columns if not c.startswith("_")]

        summary_rows = []
        for col in data_cols:
            counts = full_df[col].fillna("No Answer").value_counts().reset_index()
            counts.columns = ["Response", "Count (n)"]
            counts["Percentage (%)"] = (counts["Count (n)"] / len(full_df) * 100).round(1)
            summary_rows.append({
                "Question": col,
                "Top Answer (Mode)": counts.iloc[0]["Response"],
                "Top Answer %": f"{counts.iloc[0]['Percentage (%)']}%",
                "Unique Options": len(counts),
                "Total Answered (n)": int(full_df[col].notna().sum()),
            })
        summary_df = pd.DataFrame(summary_rows)

        if selected_page == "Data Analytics":
            m1, m2, m3, m4 = st.columns(4, gap="large")
            m1.markdown(f'<div class="kpi-card"><div class="kpi-lbl">Total Responses</div><div class="kpi-val">{len(full_df)}</div></div>', unsafe_allow_html=True)
            m2.markdown(f'<div class="kpi-card sky"><div class="kpi-lbl">National (India)</div><div class="kpi-val">{nat_count}</div></div>', unsafe_allow_html=True)
            m3.markdown(f'<div class="kpi-card coral"><div class="kpi-lbl">International</div><div class="kpi-val">{intl_count}</div></div>', unsafe_allow_html=True)
            m4.markdown(f'<div class="kpi-card navy"><div class="kpi-lbl">Completeness</div><div class="kpi-val">{completeness}%</div></div>', unsafe_allow_html=True)

            tab_charts, tab_ct, tab_os, tab_cluster, tab_raw = st.tabs([
                "📊 Visual Charts",
                "🔀 Cross-Tab Builder",
                "🧮 OS Calculator (Editable)",
                "🎯 Cluster Analysis (Editable)",
                "📝 Raw Data Editor (In-App)",
            ])

            with tab_charts:
                for col in data_cols:
                    counts = full_df[col].fillna("No Answer").value_counts().reset_index()
                    counts.columns = ["Response", "Count (n)"]
                    counts["Percentage (%)"] = (counts["Count (n)"] / len(full_df) * 100).round(1)
                    with st.expander(f"📊 {col} — Top: {counts.iloc[0]['Response']} ({counts.iloc[0]['Percentage (%)']}%)", expanded=True):
                        g1, g2 = st.columns([1.2, 1])
                        with g1:
                            fig_bar = px.bar(counts, x="Response", y="Percentage (%)", text="Percentage (%)", color="Response", color_discrete_sequence=CHART_PALETTE)
                            fig_bar.update_traces(texttemplate="%{text}%", textposition="outside")
                            fig_bar.update_layout(showlegend=False, height=300, plot_bgcolor="white")
                            st.plotly_chart(fig_bar, use_container_width=True)
                        with g2:
                            st.dataframe(counts, use_container_width=True, hide_index=True)

            with tab_ct:
                if len(data_cols) >= 2:
                    c1, c2 = st.columns(2)
                    row_var = c1.selectbox("Rows (Segment by):", data_cols, index=0)
                    col_var = c2.selectbox("Columns (Compare):", data_cols, index=1)
                    ct = (pd.crosstab(full_df[row_var], full_df[col_var], normalize="index") * 100).round(1)
                    st.dataframe(ct, use_container_width=True)

                    ct_buf = io.BytesIO()
                    ct.to_excel(ct_buf, engine="openpyxl")
                    st.download_button(
                        "📥 Download Cross-Tab (.xlsx)",
                        data=ct_buf.getvalue(),
                        file_name=f"{active_project['name'].replace(' ', '_')}_CrossTab.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                else:
                    st.info("Need at least 2 questions to build a Cross-Tab.")

            with tab_os:
                st.subheader("🧮 Editable OS (Overall / Opportunity Score) Formula")
                st.caption("Define your own numeric weights or formula. Any client can edit the formula on the fly and see recalculated scores instantly.")

                os_col = st.selectbox("Select Question / Column to score:", options=data_cols, key=f"os_col_{survey_id}")
                unique_opts = sorted([str(x) for x in full_df[os_col].dropna().unique().tolist()])

                st.markdown("**1. Assign Score / Weight to each option (editable):**")
                default_weights = pd.DataFrame([
                    {"Option": opt, "Weight / Score": float(len(unique_opts) - idx)}
                    for idx, opt in enumerate(unique_opts)
                ])
                edited_weights = st.data_editor(
                    default_weights,
                    num_rows="fixed",
                    use_container_width=True,
                    key=f"os_w_{survey_id}_{os_col}",
                )

                weight_map = dict(zip(edited_weights["Option"].astype(str), edited_weights["Weight / Score"].astype(float)))
                temp_scores = full_df[os_col].astype(str).map(weight_map)

                top2_opts = edited_weights.sort_values("Weight / Score", ascending=False).head(2)["Option"].astype(str).tolist()
                bot2_opts = edited_weights.sort_values("Weight / Score", ascending=True).head(2)["Option"].astype(str).tolist()

                base_valid = int(temp_scores.notna().sum())
                mean_score = float(temp_scores.mean()) if base_valid > 0 else 0.0
                top_2_box = float((full_df[os_col].astype(str).isin(top2_opts).sum() / max(base_valid, 1)) * 100)
                bottom_2_box = float((full_df[os_col].astype(str).isin(bot2_opts).sum() / max(base_valid, 1)) * 100)
                net_score = top_2_box - bottom_2_box

                st.markdown("**2. Edit your OS Formula:**")
                st.caption("Available variables: `Mean`, `Top2Box`, `Bottom2Box`, `NetScore`, `Base`")
                os_formula = st.text_input(
                    "OS Formula:",
                    value="(Top2Box * 0.6) + (Mean * 10 * 0.4)",
                    key=f"os_formula_{survey_id}",
                )

                try:
                    safe_vars = {
                        "Mean": mean_score,
                        "Top2Box": top_2_box,
                        "Bottom2Box": bottom_2_box,
                        "NetScore": net_score,
                        "Base": base_valid,
                    }
                    os_result = float(eval(os_formula, {"__builtins__": {}}, safe_vars))
                except Exception as e:
                    os_result = 0.0
                    st.error(f"Formula error: {e}")

                oc1, oc2, oc3, oc4 = st.columns(4)
                oc1.metric("Calculated OS", f"{os_result:.2f}")
                oc2.metric("Mean Score", f"{mean_score:.2f}")
                oc3.metric("Top-2 Box", f"{top_2_box:.1f}%")
                oc4.metric("Bottom-2 Box", f"{bottom_2_box:.1f}%")

                os_summary_df = pd.DataFrame([{
                    "Question": os_col,
                    "Base (n)": base_valid,
                    "Mean": round(mean_score, 2),
                    "Top2Box (%)": round(top_2_box, 1),
                    "Bottom2Box (%)": round(bottom_2_box, 1),
                    "NetScore (%)": round(net_score, 1),
                    "Formula": os_formula,
                    "Calculated OS": round(os_result, 2),
                }])
                st.download_button(
                    "📥 Download OS Calculation (.csv)",
                    data=os_summary_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"{active_project['name'].replace(' ', '_')}_OS_Score.csv",
                    mime="text/csv",
                )

            with tab_cluster:
                st.subheader("🎯 Editable Cluster Analysis (K-Means Segmentation)")
                st.caption("Choose which columns to cluster, adjust the number of clusters (K), and rename segments for your client.")

                if len(full_df) < 3 or len(data_cols) < 1:
                    st.info("Need at least 3 responses and 1 question column to run clustering.")
                else:
                    cl_c1, cl_c2 = st.columns([2, 1])
                    cluster_cols = cl_c1.multiselect(
                        "Select Columns / Attributes for Clustering:",
                        options=data_cols,
                        default=data_cols[:min(3, len(data_cols))],
                        key=f"cl_cols_{survey_id}",
                    )
                    max_k = min(6, max(2, len(full_df) - 1))
                    n_clusters = cl_c2.slider("Number of Clusters (K):", min_value=2, max_value=max_k, value=min(3, max_k), key=f"cl_k_{survey_id}")

                    if cluster_cols:
                        try:
                            from sklearn.cluster import KMeans
                            from sklearn.preprocessing import StandardScaler

                            X_num = pd.DataFrame()
                            for cc in cluster_cols:
                                X_num[cc] = full_df[cc].fillna("Missing").astype("category").cat.codes

                            X_scaled = StandardScaler().fit_transform(X_num)
                            km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                            labels = km.fit_predict(X_scaled)

                            st.markdown("**Customize Cluster Names:**")
                            name_cols = st.columns(n_clusters)
                            cluster_names = {}
                            for ki in range(n_clusters):
                                cluster_names[ki] = name_cols[ki].text_input(
                                    f"Cluster {ki + 1} Name:",
                                    value=f"Segment {ki + 1}",
                                    key=f"cl_name_{survey_id}_{ki}",
                                )

                            cl_df = full_df[data_cols].copy()
                            cl_df["Cluster"] = [cluster_names[l] for l in labels]

                            cl_counts = cl_df["Cluster"].value_counts().reset_index()
                            cl_counts.columns = ["Cluster", "Respondents (n)"]
                            cl_counts["Share (%)"] = (cl_counts["Respondents (n)"] / len(cl_df) * 100).round(1)

                            g1, g2 = st.columns([1.2, 1])
                            with g1:
                                fig_cl = px.pie(
                                    cl_counts,
                                    names="Cluster",
                                    values="Respondents (n)",
                                    hole=0.45,
                                    color_discrete_sequence=CHART_PALETTE,
                                )
                                fig_cl.update_layout(height=320, margin=dict(l=10, r=10, t=20, b=10))
                                st.plotly_chart(fig_cl, use_container_width=True)
                            with g2:
                                st.dataframe(cl_counts, use_container_width=True, hide_index=True)

                            st.markdown("**Clustered Respondent Data:**")
                            st.dataframe(cl_df.head(50), use_container_width=True, hide_index=True)

                            st.download_button(
                                "📥 Download Clustered Data (.csv)",
                                data=cl_df.to_csv(index=False).encode("utf-8"),
                                file_name=f"{active_project['name'].replace(' ', '_')}_Clusters.csv",
                                mime="text/csv",
                            )
                        except ImportError:
                            st.error("Please add `scikit-learn` to your `requirements.txt` file and reboot the app.")
                        except Exception as e:
                            st.error(f"Clustering error: {e}")
                    else:
                        st.warning("Select at least 1 column above to generate clusters.")

            with tab_raw:
                st.subheader("Live Raw Data Editor")
                st.caption("Edit any cell directly below, then click **Save Edits to Database**. Status & QC flags (`_status`, `_terminated_at`, `_qc_status`) are included automatically.")
                editable_cols = [c for c in full_df.columns if c not in ["_row_id", "_submitted_at"]]
                edited_df = st.data_editor(
                    full_df[editable_cols],
                    num_rows="fixed",
                    use_container_width=True,
                    key=f"raw_editor_{survey_id}",
                )
                e1, e2 = st.columns([1.2, 2])
                with e1:
                    if st.button("💾 Save Edits to Database", use_container_width=True):
                        with st.spinner("Saving changes..."):
                            for idx_row, row_vals in edited_df.iterrows():
                                rec_id = full_df.loc[idx_row, "_row_id"]
                                clean_dict = {k: (None if pd.isna(v) else v) for k, v in row_vals.to_dict().items()}
                                supabase.table("responses").update({"answers_json": clean_dict}).eq("id", rec_id).execute()
                            st.success("✅ Raw data updated! Refreshing charts...")
                            st.rerun()
                with e2:
                    raw_csv = full_df[editable_cols].to_csv(index=False).encode("utf-8")
                    st.download_button(
                        "📥 Download Raw Data (.csv)",
                        data=raw_csv,
                        file_name=f"{active_project['name'].replace(' ', '_')}_RawData.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

        if selected_page == "Executive Reports":
            st.subheader("Final Statistical Summary Table")
            st.dataframe(summary_df, use_container_width=True, hide_index=True)

            if st.button("✨ Generate AI Executive Summary"):
                with st.spinner("Analyzing survey data..."):
                    try:
                        st.session_state.ai_summary = call_gemini_text(
                            f"Write a concise executive summary for this survey data (Total: {len(full_df)}, National: {nat_count}, International: {intl_count}):\n{summary_df.to_string(index=False)}"
                        )
                    except Exception as e:
                        st.error(f"Error: {e}")
            if "ai_summary" in st.session_state:
                st.info(st.session_state.ai_summary)

            st.divider()
            st.subheader("📦 Client Download Center")

            st.markdown("**📊 3 Types of Final Data Tables (2 Sheets Each: Hyperlinked Index → Tables)**")
            banner_options = [c for c in data_cols if full_df[c].nunique() <= 10]
            sig_banner = st.selectbox(
                "Select Banner Column for Significance Testing (Table 3 - Letters A, B, C...):",
                options=banner_options if banner_options else data_cols,
                index=0,
            )

            t1_bytes = _build_two_sheet_excel(
                active_project["name"], "Table 1: Overall Base & %", full_df, data_cols, active_questions, mode="overall"
            )
            t2_bytes = _build_two_sheet_excel(
                active_project["name"], "Table 2: Statement Base & %", full_df, data_cols, active_questions, mode="statement"
            )
            t3_bytes = _build_two_sheet_excel(
                active_project["name"], f"Table 3: Sig Test ({sig_banner})", full_df, data_cols, active_questions, mode="sig", banner_col=sig_banner
            )

            tb1, tb2, tb3 = st.columns(3)
            with tb1:
                st.download_button(
                    "📥 1. Overall Base & % (.xlsx)",
                    data=t1_bytes,
                    file_name=f"{active_project['name'].replace(' ', '_')}_Table1_Overall_Base.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            with tb2:
                st.download_button(
                    "📥 2. Statement Base & % (.xlsx)",
                    data=t2_bytes,
                    file_name=f"{active_project['name'].replace(' ', '_')}_Table2_Statement_Base.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            with tb3:
                st.download_button(
                    "📥 3. Sig Test Letters (.xlsx)",
                    data=t3_bytes,
                    file_name=f"{active_project['name'].replace(' ', '_')}_Table3_Sig_Letters.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

            excel_buf = io.BytesIO()
            with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
                summary_df.to_excel(writer, sheet_name="Final_Summary_Tables", index=False)
                if len(data_cols) >= 2:
                    auto_ct = (pd.crosstab(full_df[data_cols[0]], full_df[data_cols[1]], normalize="index") * 100).round(1)
                    auto_ct.to_excel(writer, sheet_name="CrossTab_Pct")
                full_df[[c for c in full_df.columns if not c.startswith("_")]].to_excel(writer, sheet_name="Raw_Data", index=False)

            dl1, dl2, dl3 = st.columns(3)
            with dl1:
                st.download_button(
                    "📥 All-in-One Report (.xlsx)",
                    data=excel_buf.getvalue(),
                    file_name=f"{active_project['name'].replace(' ', '_')}_Full_Report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            with dl2:
                st.download_button(
                    "📥 Final Summary (.csv)",
                    data=summary_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"{active_project['name'].replace(' ', '_')}_Summary.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            with dl3:
                st.download_button(
                    "📥 Raw Data (.csv)",
                    data=full_df[[c for c in full_df.columns if not c.startswith("_")]].to_csv(index=False).encode("utf-8"),
                    file_name=f"{active_project['name'].replace(' ', '_')}_RawData.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            st.divider()
            st.subheader("🎨 Brand Your PowerPoint Deck & Choose Chart Types")
            logo_file = st.file_uploader(
                "Upload Client Company Logo (optional — uses saved Survey Logo if blank):",
                type=["png", "jpg", "jpeg"],
                key=f"ppt_logo_{survey_id}",
            )
            logo_bytes = logo_file.read() if logo_file else decode_image_b64(saved_logo_b64)

            chart_options = [
                "Column Chart",
                "Bar Chart (Horizontal)",
                "Pie Chart",
                "Donut Chart",
                "Line Graph",
                "Spider / Radar Chart",
            ]
            with st.expander("Customize Chart Type per Question (Optional — auto-cycles by default)"):
                chart_type_map = {}
                for idx, col in enumerate(data_cols):
                    chart_type_map[col] = st.selectbox(
                        f"Chart for {col}:",
                        options=chart_options,
                        index=idx % len(chart_options),
                        key=f"ppt_ct_{survey_id}_{col}",
                    )

            pptx_bytes = build_editable_pptx(
                active_project["name"],
                full_df,
                data_cols,
                active_questions,
                nat_count,
                intl_count,
                st.session_state.get("ai_summary", ""),
                logo_bytes=logo_bytes,
                chart_type_map=chart_type_map,
            )
            st.download_button(
                "📊 Download Branded Multi-Chart PowerPoint (.pptx)",
                data=pptx_bytes,
                file_name=f"{active_project['name'].replace(' ', '_')}_Presentation.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True,
            )
    else:
        st.info("No responses yet. Put your survey LIVE and share your links from **Survey & Link**!")

    render_page_nav(selected_page)


# =========================================================
# PAGE 7: SETTINGS
# =========================================================
elif selected_page == "Settings":
    st.markdown(
        '<div class="page-heading">Settings</div>'
        '<div class="page-desc">Manage your account profile, security, billing, and active project.</div>',
        unsafe_allow_html=True,
    )
    tab_prof, tab_sec, tab_bill, tab_proj = st.tabs(["👤 Profile", "🔐 Security", "💳 Plan & Billing", "⚙️ Project"])

    with tab_prof:
        new_name = st.text_input("Full Name", value=profile.get("full_name") or "")
        new_company = st.text_input("Company / Brand Name", value=profile.get("company") or "")
        if st.button("Save Profile"):
            supabase.table("profiles").update({"full_name": new_name.strip(), "company": new_company.strip()}).eq("id", user_id).execute()
            st.success("Profile updated!")
            st.rerun()

    with tab_sec:
        new_pwd = st.text_input("New Password (min 6 chars)", type="password")
        confirm_pwd = st.text_input("Confirm New Password", type="password")
        if st.button("Update Password"):
            if len(new_pwd) < 6 or new_pwd != confirm_pwd:
                st.warning("Password must be at least 6 characters and match.")
            else:
                supabase.auth.update_user({"password": new_pwd})
                st.success("Password updated!")

    with tab_bill:
        st.markdown(f"**Current Plan:** {limits['label']}")
        st.write(f"• Projects used: **{len(user_projects)} / {limits['max_projects']}**")
        st.divider()

        if plan != "owner":
            st.subheader("Choose Your Plan (After 2 Free Trials)")
            p1, p2, p3 = st.columns(3, gap="large")
            with p1:
                with st.container(border=True):
                    st.markdown("### 🗓️ Weekly")
                    st.markdown("## ₹499 `/ week`")
                    st.caption("• Up to 5 Projects\n• 1,000 Responses\n• Multi-Country Links & PPTX")
                    st.link_button("Choose Weekly →", "https://razorpay.com", use_container_width=True)
            with p2:
                with st.container(border=True):
                    st.markdown("### ⭐ Monthly")
                    st.markdown("## ₹1,499 `/ mo`")
                    st.caption("• Up to 20 Projects\n• 5,000 Responses\n• Full Analytics, OS & Clusters")
                    st.link_button("Choose Monthly →", "https://razorpay.com", use_container_width=True)
            with p3:
                with st.container(border=True):
                    st.markdown("### 🚀 Yearly")
                    st.markdown("## ₹11,999 `/ yr`")
                    st.caption("• Unlimited Projects\n• Unlimited Responses\n• White-Label Logo & Priority Support")
                    st.link_button("Choose Yearly →", "https://razorpay.com", use_container_width=True)

    with tab_proj:
        if active_project:
            edit_pname = st.text_input("Project Name", value=active_project["name"])
            edit_pdesc = st.text_input("Description", value=active_project.get("description") or "")
            if st.button("Save Project Details"):
                supabase.table("projects").update({"name": edit_pname.strip(), "description": edit_pdesc.strip()}).eq("id", active_project["id"]).execute()
                st.success("Project updated!")
                st.rerun()
            if st.button("🗑️ Delete Active Project"):
                supabase.table("projects").delete().eq("id", active_project["id"]).execute()
                st.session_state.pop("active_project_id", None)
                st.session_state.nav_page = "My Projects"
                st.rerun()

    render_page_nav("Settings")
