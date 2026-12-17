import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

st.set_page_config(page_title="ResearchFlow AI", page_icon="📊")

# Connect to Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

# Read survey_id from the global link (e.g., ?survey_id=1)
survey_id = st.query_params.get("survey_id", "1")

st.title(f"ResearchFlow AI — Survey #{survey_id}")
st.write("Thank you for participating in this research study.")

with st.form("survey_form"):
    q1 = st.radio("Q1. Have you used voice-based AI?", ["Yes", "No"])
    q2 = st.selectbox(
        "Q2. If yes, how frequently do you use it?",
        ["Not applicable", "Daily", "Weekly", "Monthly", "Rarely"]
    )
    age = st.selectbox("Age Group:", ["18-24", "25-34", "35-44", "45+"])
    submitted = st.form_submit_button("Submit Survey")

if submitted:
    # Read existing data and append the new row
    existing_data = conn.read(ttl=0)
    new_row = pd.DataFrame([{
        "Survey_ID": survey_id,
        "Q1_Voice_AI": q1,
        "Q2_Frequency": q2,
        "Age": age
    }])
    updated_df = pd.concat([existing_data, new_row], ignore_index=True)
    conn.update(data=updated_df)
    st.success("Thank you! Your response has been saved permanently.")

with st.expander("Admin: View & Download Live Results"):
    df = conn.read(ttl=0)
    st.dataframe(df)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", csv, "responses.csv", "text/csv")
