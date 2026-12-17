import io
import json
from google import genai
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="ResearchFlow AI", page_icon="📊", layout="wide")

conn = st.connection("gsheets", type=GSheetsConnection)
survey_id = st.query_params.get("survey_id", "1")

st.title("ResearchFlow AI")

tab1, tab2 = st.tabs(
    [f"📝 Live Survey (#{survey_id})", "🤖 AI Questionnaire Generator"]
)

# ================= TAB 1: LIVE SURVEY + ADMIN =================
with tab1:
  st.write("Thank you for participating in this research study.")

  q1 = st.radio("Q1. Have you used voice-based AI?", ["Yes", "No"])
  if q1 == "Yes":
    q2 = st.selectbox(
        "Q2. How frequently do you use it?",
        ["Daily", "Weekly", "Monthly", "Rarely"],
    )
  else:
    q2 = "Not applicable"
    st.info("Skipping Q2 because you selected 'No' for Q1.")

  age = st.selectbox("Age Group:", ["18-24", "25-34", "35-44", "45+"])

  if st.button("Submit Survey"):
    try:
      existing_data = conn.read(ttl=0)
    except Exception:
      existing_data = pd.DataFrame(
          columns=["Survey_ID", "Q1_Voice_AI", "Q2_Frequency", "Age"]
      )

    new_row = pd.DataFrame([{
        "Survey_ID": str(survey_id),
        "Q1_Voice_AI": q1,
        "Q2_Frequency": q2,
        "Age": age,
    }])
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

      st.subheader("2. Cross-tab: Voice AI Usage by Age Group (%)")
      ct_age_q1 = (
          pd.crosstab(df["Age"], df["Q1_Voice_AI"], normalize="index") * 100
      ).round(1)
      st.dataframe(ct_age_q1)

      st.subheader("3. Cross-tab: Frequency by Age Group (%)")
      ct_age_q2 = (
          pd.crosstab(df["Age"], df["Q2_Frequency"], normalize="index") * 100
      ).round(1)
      st.dataframe(ct_age_q2)

      buffer = io.BytesIO()
      with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Raw_Data", index=False)
        ct_age_q1.to_excel(writer, sheet_name="Usage_by_Age_Pct")
        ct_age_q2.to_excel(writer, sheet_name="Frequency_by_Age_Pct")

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

                    Research Brief:
                    {brief}
                    """
          response = client.models.generate_content(
              model="gemini-3.8-flash",
              contents=prompt,
          )
          raw_text = (
              response.text.strip().removeprefix("```json").removesuffix("```")
          )
          try:
            questions = json.loads(raw_text)
            st.success("Questionnaire generated!")
            st.json(questions)
            st.download_button(
                "Download Questionnaire JSON",
                data=json.dumps(questions, indent=2),
                file_name="questionnaire.json",
                mime="application/json",
            )
          except Exception:
            st.write(response.text)
        except Exception as e:
          st.error(f"API Error: {e}")
