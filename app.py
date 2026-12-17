import io
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="ResearchFlow AI", page_icon="📊")

# Google Sheets connection
conn = st.connection("gsheets", type=GSheetsConnection)

# URL se survey_id read karein (e.g., ?survey_id=1)
survey_id = st.query_params.get("survey_id", "1")

st.title(f"ResearchFlow AI — Survey #{survey_id}")
st.write("Thank you for participating in this research study.")

# --- SKIP LOGIC (Form ke bahar rakha hai taaki live hide/show ho) ---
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

# --- ADMIN DASHBOARD & CROSS-TABS ---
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

    # Excel file taiyaar karein (multiple sheets ke saath)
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
