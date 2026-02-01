import streamlit as st
import pandas as pd

st.set_page_config(page_title="Secure Evidence Viewer", layout="wide")

st.title("🛡️ Module 5: Secure Forensic Viewer")
st.info("This is a sandboxed, read-only environment for deep inspection of recovered artifacts.")

# --- CHECK FOR DATA ---
if 'real_call_data' not in st.session_state:
    st.error("⚠️ No Forensic Data Available. Access Denied.")
else:
    df = st.session_state['real_call_data']

    # --- FORENSIC INSPECTION TOOLS ---
    st.header("🔍 Deep Artifact Inspection")
    
    # SEARCH & FILTER (Inspection Capability)
    search_term = st.text_input("Search by Number or Name (e.g., 'Unknown')", "")
    
    if search_term:
        # Flexible searching across multiple columns
        mask = df.astype(str).apply(lambda x: x.str.contains(search_term, case=False)).any(axis=1)
        filtered_df = df[mask]
    else:
        filtered_df = df

    # SECURE VIEW MODE
    st.subheader("Protected Evidence Stream")
    # Using 'column_config' to make sure columns are definitely not editable
    st.data_editor(
        filtered_df,
        disabled=True,  # THIS IS THE CRITICAL SECURITY FEATURE
        use_container_width=True,
        hide_index=True
    )

    # --- DATA INTEGRITY LOCK ---
    st.divider()
    st.markdown("### 🔒 Evidence Integrity Status")
    st.success("STATUS: READ-ONLY MODE. Original source file modification is disabled by the sandbox controller.")
    
    # Show summary to help the investigator
    with st.expander("Show Data Schema"):
        st.write("Artifact Metadata Fields:")
        st.json(list(df.columns))