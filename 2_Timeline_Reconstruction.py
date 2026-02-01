import streamlit as st
import pandas as pd

st.set_page_config(page_title="Timeline Reconstruction", layout="wide")

st.title("📅 Module 3: Timeline Reconstruction")
st.info("This module organizes all extracted artifacts chronologically for easier investigation.")

# --- DATA RETRIEVAL ---
# We check for both Call Logs and Messages in Session State
calls_exist = 'real_call_data' in st.session_state
# (Note: You can add 'real_msg_data' once you extract messages in Part 1)

if not calls_exist:
    st.error("⚠️ No data found. Please go to the Main App and extract logs first.")
else:
    with st.spinner("Reconstructing event timeline..."):
        # 1. Get Call Logs
        df_calls = st.session_state['real_call_data'].copy()
        df_calls['Source'] = "📞 Call Log"
        # Ensure we use 'Number' as the standard identifier
        df_calls = df_calls.rename(columns={'Number': 'Identifier'})

        # 2. Prepare for Merge
        # In the future, you will add your Message DataFrame here:
        # df_msgs = st.session_state['real_msg_data'].copy()
        # df_msgs['Source'] = "💬 Message"
        
        # 3. Combine Artifacts
        # For now, we work with calls. Later: pd.concat([df_calls, df_msgs])
        timeline_df = df_calls 

        # 4. Standardize Timestamps & Sort
        timeline_df['Timestamp'] = pd.to_datetime(timeline_df['Timestamp'])
        timeline_df = timeline_df.sort_values(by='Timestamp', ascending=False)

        # 5. Display the Chronological Master List
        st.subheader("Unified Chronological Event Log")
        
        # Filter columns for a clean forensic view
        display_cols = ['Timestamp', 'Source', 'Identifier', 'Call Type', 'Duration (sec)']
        # Only show columns that exist in the current dataframe
        final_cols = [c for c in display_cols if c in timeline_df.columns]
        
        st.dataframe(timeline_df[final_cols], use_container_width=True)

        st.success(f"Timeline successfully reconstructed with {len(timeline_df)} events.")

# --- ANALYTIC VIEW ---
if calls_exist:
    st.divider()
    st.subheader("📈 Event Density")
    # A quick chart showing when the most activity occurred
    timeline_df['Date'] = timeline_df['Timestamp'].dt.date
    chart_data = timeline_df.groupby('Date').size()
    st.line_chart(chart_data)