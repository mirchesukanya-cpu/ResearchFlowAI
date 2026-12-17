import io
import json
from google import genai
from google.genai import types
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="ResearchFlow AI", page_icon="📊", layout="wide")

conn = st.connection("gsheets", type=GSheetsConnection)
survey_id = st.query_params.get("survey_id", "1")
mode = st.query_params.get("mode", "survey")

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

URBANSTYLE_TEMPLATE = [
    {
        "id": "Q1_Frequency",
        "text": "Q1. How often do you shop for clothing or accessories online?",
        "type": "radio",
        "options": ["Weekly", "2-3 times a month", "Once a month", "Rarely"],
        "skip_logic": None,
    },
    {
        "id": "Q2_Abandoned",
        "text": "Q2. Have you left items in your UrbanStyle cart without buying in the last 3 months?",
        "type": "radio",
        "options": ["Yes", "No"],
        "skip_logic": None,
    },
    {
        "id": "Q3_Reason",
        "text": "Q3. What were the main reasons you didn't complete the purchase?",
        "type": "multiselect",
        "options": [
            "High delivery fees",
            "Sizing/fit doubts",
            "Slow shipping",
            "Payment issues",
            "Found cheaper elsewhere",
            "Just browsing",
        ],
        "skip_logic": {"if": "Q2_Abandoned", "equals": "Yes"},
    },
    {
        "id": "Q4_Incentive",
        "text": "Q4. Which offer would most encourage you to complete your order?",
        "type": "selectbox",
        "options": [
            "Free shipping",
            "10-15% cart discount",
            "Faster 1-2 day delivery",
            "Easy UPI / Pay Later",
            "Try-at-home / easy returns",
        ],
        "skip_logic": None,
    },
    {
        "id": "Q5_Age",
        "text": "Q5. What is your age group?",
        "type": "selectbox",
        "options": ["18-24", "25-32", "33-40"],
        "skip_logic": None,
    },
]


# --- Save & Load Active Survey from Google Sheets (with 60s caching & strip fix) ---
def save_active_questions(sid, questions_list):
  try:
    df_s = conn.read(worksheet="Active_Survey", ttl=60)
    df_s = df_s[df_s["Survey_ID"].astype(str).str.strip() != str(sid).strip()]
  except Exception:
    df_s = pd.DataFrame(columns=["Survey_ID", "Questions_JSON"])

  new_row = pd.DataFrame([{
      "Survey_ID": str(sid).strip(),
      "Questions_JSON": json.dumps(questions_list),
  }])
  updated = pd.concat([df_s, new_row], ignore_index=True)
  conn.update(worksheet="Active_Survey", data=updated)
  st.cache_data.clear()


def load_active_questions(sid):
  try:
    df_s = conn.read(worksheet="Active_Survey", ttl=60)
    match = df_s[df_s["Survey_ID"].astype(str).str.strip() == str(sid).strip()]
    if not match.empty:
      return json.loads(match.iloc[-1]["Questions_JSON"])
  except Exception:
    pass
  return DEFAULT_QUESTIONS


# Always load the live survey from Google Sheets (cached for 60s)
active_questions = load_active_questions(survey_id)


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


st.title("ResearchFlow AI")

if mode == "admin":
  admin_password = st.secrets.get("ADMIN_PASSWORD", "")
  if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

  if not st.session_state.admin_authenticated:
    st.subheader("🔒 Admin Login")
    pwd = st.text_input("Enter Admin Password:", type="password")
    if st.button("Login"):
      if admin_password and pwd == admin_password:
        st.session_state.admin_authenticated = True
        st.rerun()
      else:
        st.error("Incorrect password (or ADMIN_PASSWORD not set in Secrets).")
    st.stop()

  tab1, tab2, tab3 = st.tabs([
      "🤖 AI Questionnaire Generator",
      f"📝 Survey Preview & Link (#{survey_id})",
      "📊 Statistical Report & Insights",
  ])

  with tab1:
    st.subheader("Generate a Questionnaire from Your Research Brief")
    brief = st.text_area(
        "Paste your research problem, objectives, and target audience:",
        placeholder=(
            "Example: Understand voice-based AI usage, satisfaction, and"
            " barriers among Indian adults aged 18-45."
        ),
        height=120,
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
            st.success(
                f"Survey #{survey_id} is now LIVE for everyone! Refresh the"
                " public link to verify."
            )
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

  with tab2:
    st.subheader("🔗 Public Survey Link (Share with respondents)")
    public_url = f"https://researchflowai-f8pqbsuj748jmxqkzyzpk6.streamlit.app/?survey_id={survey_id}"
    st.code(public_url, language="text")

    with st.expander("Admin: Load a Saved Questionnaire (JSON)"):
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

    render_survey(active_questions)

  with tab3:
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

      st.subheader("📌 Key Survey Metrics")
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

      m1, m2, m3, m4 = st.columns(4)
      m1.metric("👥 Total Responses", total_resp)
      m2.metric("✅ Data Completeness", f"{completeness}%")
      m3.metric("📋 Active Surveys", unique_surveys)
      m4.metric("❓ Questions Analyzed", total_questions)

      st.divider()

      st.subheader("📈 Visual Breakdown & Frequency Tables")
      summary_rows = []

      for col in cols:
        counts = df[col].fillna("No Answer").value_counts().reset_index()
        counts.columns = ["Response", "Count (n)"]
        counts["Percentage (%)"] = (
            counts["Count (n)"] / total_resp * 100
        ).round(1)

        top_answer = counts.iloc[0]["Response"]
        top_pct = counts.iloc[0]["Percentage (%)"]
        summary_rows.append({
            "Question": col,
            "Top Answer (Mode)": top_answer,
            "Top Answer %": f"{top_pct}%",
            "Unique Options": len(counts),
            "Total Answered (n)": int(df[col].notna().sum()),
        })

        with st.expander(
            f"📊 {col}  —  Top Answer: {top_answer} ({top_pct}%)", expanded=True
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
            )
            fig_bar.update_traces(texttemplate="%{text}%", textposition="outside")
            fig_bar.update_layout(showlegend=False, height=320)
            st.plotly_chart(fig_bar, use_container_width=True)
          with g2:
            if len(counts) <= 6:
              fig_pie = px.pie(
                  counts,
                  names="Response",
                  values="Count (n)",
                  hole=0.4,
                  title="Distribution (n)",
              )
              fig_pie.update_layout(height=320)
              st.plotly_chart(fig_pie, use_container_width=True)
            st.dataframe(counts, use_container_width=True, hide_index=True)

      st.subheader("📋 Overall Statistical Summary Table")
      summary_df = pd.DataFrame(summary_rows)
      st.dataframe(summary_df, use_container_width=True, hide_index=True)

      st.divider()

      ct = pd.DataFrame()
      if len(cols) >= 2:
        st.subheader("🔀 Cross-Tabulation Analysis (%)")
        c1, c2 = st.columns(2)
        row_var = c1.selectbox("Rows (Segment by):", cols, index=0)
        col_var = c2.selectbox("Columns (Compare):", cols, index=1)

        ct = (
            pd.crosstab(df[row_var], df[col_var], normalize="index") * 100
        ).round(1)
        ct_count = pd.crosstab(df[row_var], df[col_var])

        st.write("**Percentage Breakdown (%)**")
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
        )
        st.plotly_chart(fig_ct, use_container_width=True)

        with st.expander("View Raw Cross-tab Counts (n)"):
          st.dataframe(ct_count, use_container_width=True)

      st.divider()

      st.subheader("🤖 AI Executive Summary & Insights")
      if st.button("✨ Generate AI Analysis Summary"):
        if "GEMINI_API_KEY" not in st.secrets:
          st.error("Please add GEMINI_API_KEY in Streamlit Secrets.")
        else:
          with st.spinner("Analyzing survey data..."):
            try:
              stats_text = summary_df.to_string(index=False)
              ct_text = (
                  ct.to_string() if not ct.empty else "No cross-tab selected."
              )
              prompt = f"""
              You are a senior market research analyst.
              Write a clear, concise executive summary report for the following survey data (Total Responses: {total_resp}).
              Include:
              1. **Executive Overview** (2 sentences)
              2. **Top Key Insights** (3–4 bullet points with exact numbers & %)
              3. **Segment Highlights** (based on the cross-tab)
              4. **Actionable Recommendations** (2–3 concise bullets)

              Statistical Summary:
              {stats_text}

              Cross-tab (%):
              {ct_text}
              """
              st.session_state.ai_summary = call_gemini_text(prompt)
            except Exception as e:
              st.error(f"Error generating summary: {e}")

      if "ai_summary" in st.session_state:
        st.info(st.session_state.ai_summary)

      st.divider()

      with st.expander("🗂️ View Raw Survey Data"):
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
  render_survey(active_questions)
