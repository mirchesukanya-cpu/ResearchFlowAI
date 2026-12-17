import io
import json
from google import genai
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="ResearchFlow AI", page_icon="📊", layout="wide")

conn = st.connection("gsheets", type=GSheetsConnection)
survey_id = st.query_params.get("survey_id", "1")

# Default fallback questionnaire if none has been generated/uploaded yet
DEFAULT_QUESTIONS = [
    {
        "id": "Q1_Voice_AI",
        "text": "Q1. Have you used voice-based AI?",
        "type": "radio",
        "options": ["Yes", "No"],
        "skip_logic": None,
    },
    {
        "id": "Q2_Frequency",
        "text": "Q2. How frequently do you use it?",
        "type": "selectbox",
        "options": ["Daily", "Weekly", "Monthly", "Rarely"],
        "skip_logic": {"if": "Q1_Voice_AI", "equals": "Yes"},
    },
    {
        "id": "Age",
        "text": "Age Group:",
        "type": "selectbox",
        "options": ["18-24", "25-34", "35-44", "45+"],
        "skip_logic": None,
    },
]

if "active_questions" not in st.session_state:
    st.session_state.active_questions = DEFAULT_QUESTIONS

st.title("ResearchFlow AI")

tab1, tab2 = st.tabs(
    [f"📝 Live Survey (#{survey_id})", "🤖 AI Questionnaire Generator"]
)

# ================= TAB 1: DYNAMIC LIVE SURVEY + ADMIN =================
with tab1:
    # Optional: Upload a saved questionnaire.json to run any survey
    with st.expander("Admin: Load a Saved Questionnaire (JSON)"):
        uploaded_file = st.file_uploader(
            "Upload questionnaire.json", type=["json"]
        )
        if uploaded_file is not None:
            try:
                loaded_q = json.load(uploaded_file)
                if isinstance(loaded_q, list) and len(loaded_q) > 0:
                    st.session_state.active_questions = loaded_q
                    st.success(f"Loaded {len(loaded_q)} questions!")
            except Exception as e:
                st.error(f"Invalid JSON file: {e}")

    st.write("Thank you for participating in this research study.")

    answers = {"Survey_ID": str(survey_id)}
    questions = st.session_state.active_questions

    for q in questions:
        q_id = str(q.get("id", q.get("text", "Q")))
        q_text = q.get("text", q_id)
        q_type = str(q.get("type", "text")).lower()
        options = q.get("options") or []

        # Basic skip logic support (handles dict format: {"if": "Q1", "equals": "Yes"})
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
            existing_data = conn.read(ttl=0)
        except Exception:
            existing_data = pd.DataFrame()

        new_row = pd.DataFrame([answers])
        updated_df = pd.concat([existing_data, new_row], ignore_index=True)
        conn.update(data=updated_df)
        st.success("Thank you! Your response has been saved permanently.")

    with st.expander("Admin: Live Results, Cross-tabs & Excel Download"):
        try:
            df = conn.read(ttl=0)
        except Exception:
            df = pd.DataFrame()

        if not df.empty:
            st.subheader("1. Raw Survey Data")
            st.dataframe(df)

            cols = [c for c in df.columns if c != "Survey_ID"]
            if len(cols) >= 2:
                st.subheader("2. Dynamic Cross-tab (%)")
                c1, c2 = st.columns(2)
                row_var = c1.selectbox("Rows:", cols, index=0)
                col_var = c2.selectbox("Columns:", cols, index=1)
                ct = (
                    pd.crosstab(df[row_var], df[col_var], normalize="index")
                    * 100
                ).round(1)
                st.dataframe(ct)

                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                    df.to_excel(writer, sheet_name="Raw_Data", index=False)
                    ct.to_excel(writer, sheet_name="CrossTab_Pct")

                st.download_button(
                    label="Download Full Excel Report (Cross-tabs)",
                    data=buffer.getvalue(),
                    file_name=f"ResearchFlowAI_Report_Survey_{survey_id}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
        else:
            st.info("No responses yet. Submit a test response above!")

# ================= TAB 2: AI QUESTIONNAIRE GENERATOR =================
with tab2:
    st.subheader("Generate a Questionnaire from Your Research Brief")
    brief = st.text_area(
        "Paste your research problem, objectives, and target audience:",
        placeholder=(
            "Example: Understand voice-based AI usage, satisfaction, and"
            " barriers among Indian adults aged 18-45."
        ),
        height=120,
    )

    if st.button("Generate Questionnaire"):
        if not brief.strip():
            st.warning("Please enter a research brief first.")
        elif "GEMINI_API_KEY" not in st.secrets:
            st.error("Please add GEMINI_API_KEY in Streamlit Settings → Secrets.")
        else:
            with st.spinner("Generating questions..."):
                try:
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                    prompt = f"""
                    You are an experienced market research specialist.
                    Based on this research brief, generate 5 clear, unbiased survey questions with options and suggested skip logic.
                    Return clean JSON only as a list of objects with keys: id, text, type, options, skip_logic.
                    For 'type', use one of: "radio", "selectbox", "multiselect", or "text".
                    For 'skip_logic', use either null or an object like {{"if": "Q1", "equals": "Yes"}}.

                    Research Brief:
                    {brief}
                    """
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=prompt,
                    )
                    raw_text = (
                        response.text.strip()
                        .removeprefix("```json")
                        .removesuffix("```")
                        .strip()
                    )
                    questions = json.loads(raw_text)
                    st.session_state.generated_questions = questions
                    st.success("Questionnaire generated!")
                except Exception as e:
                    st.error(f"Error: {e}")

    if "generated_questions" in st.session_state:
        gq = st.session_state.generated_questions
        st.json(gq)
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🚀 Launch This Survey in Live Tab"):
                st.session_state.active_questions = gq
                st.success(
                    "Survey activated! Switch to the 'Live Survey' tab to see and test it."
                )
        with col_b:
            st.download_button(
                "Download Questionnaire JSON",
                data=json.dumps(gq, indent=2),
                file_name="questionnaire.json",
                mime="application/json",
            )
