import streamlit as st
from datetime import datetime
import pandas as pd
from test import run_llm_processing

st.set_page_config(page_title="Machine Risk Dashboard", layout="wide")
st.title("🚨 Predictive Maintenance - Machine Risk Dashboard")

# Sidebar filter inputs
st.sidebar.header("🔍 Filter Options")
selected_date = st.sidebar.date_input("Select Recommended Maintenance Date", datetime.today())

# Set session state flag for first time
if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False
    st.session_state.df = pd.DataFrame()

# Button to trigger LLM processing
if st.sidebar.button("Give Analysis"):
    st.session_state.analysis_done = True  # Mark that user has clicked
    with st.spinner('🔄 Running predictive maintenance analysis, please wait...'):
        df = run_llm_processing()  # ✅ Pass selected date to LLM
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
        df['emergency_score'] = pd.to_numeric(df['emergency_score'], errors='coerce')
        df = df.sort_values(by='emergency_score', ascending=False)
        df = df.head(12)  # Show top 10 risky machines
        df['recommend_maintenance_date'] = pd.to_datetime(df['recommend_maintenance_date'], errors='coerce')
        df['predict_failure_date'] = pd.to_datetime(df['predict_failure_date'], errors='coerce')
        st.session_state.df = df  # Store it in session

# Only show results if analysis has been done
if st.session_state.analysis_done:
    df = st.session_state.df

    def highlight_emergency(row):
        score = row.get('emergency_score', 0)
        if score >= 90:
            return ['background-color: #ff4d4f'] * len(row)
        elif score >= 80:
            return ['background-color: #faad14'] * len(row)
        else:
            return ['background-color: #52c41a'] * len(row)

    # Filter by selected date
    filtered_df = df[df['recommend_maintenance_date'] == pd.to_datetime(selected_date)]

    if not filtered_df.empty:
        st.subheader(f"📅 Machines with Maintenance Recommended on {selected_date.strftime('%Y-%m-%d')}")
        styled_df = filtered_df.style.apply(highlight_emergency, axis=1)
        st.dataframe(styled_df, use_container_width=True)
    # else:
    #     st.warning("⚠️ No machines found for the selected date.")

    # Show all machines in expander
    with st.expander("📋 Show All Machines"):
        styled_all_df = df.style.apply(highlight_emergency, axis=1)
        st.dataframe(styled_all_df, use_container_width=True)
else:
    st.info("👈 Select a date and click 'Give Analysis' to start.")
