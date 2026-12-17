import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="ResearchFlow AI", page_icon="📊")

# Read the survey_id from the URL (e.g., ?survey_id=1)
survey_id = st.query_params.get("survey_id", "1")

st.title(f"ResearchFlow AI — Survey #{survey_id}")
st.write("Thank you for participating in this research study.")

# Sample Questionnaire
with st.form("survey_form"):
    q1 = st.radio(
        "Q1. Have you used voice-based AI?",
        ["Yes", "No"]
    )
    q2 = st.selectbox(
        "Q2. If yes, how frequently do you use it?",
        ["Not applicable", "Daily", "Weekly", "Monthly", "Rarely"]
    )
    age = st.selectbox(
        "Age Group:",
        ["18-24", "25-34", "35-44", "45+"]
    )
    submitted = st.form_submit_button("Submit Survey")

if submitted:
    # Save response to a CSV file
    new_row = pd.DataFrame([{
        "Survey_ID": survey_id,
        "Q1_Voice_AI": q1,
        "Q2_Frequency": q2,
        "Age": age
    }])
    file_path = "responses.csv"
    if os.path.exists(file_path):
        new_row.to_csv(file_path, mode="a", header=False, index=False)
    else:
        new_row.to_csv(file_path, index=False)
    st.success("Thank you! Your response has been recorded.")

# Admin section to view/download results
with st.expander("Admin: Download Survey Results"):
    if os.path.exists("responses.csv"):
        df = pd.read_csv("responses.csv")
        st.dataframe(df)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download CSV", csv, "responses.csv", "text/csv")
    else:
        st.info("No responses yet.")
        