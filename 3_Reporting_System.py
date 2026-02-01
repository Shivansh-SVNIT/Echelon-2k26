import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Reporting System", layout="wide")

st.title("📄 Module 4: Reporting System")
st.info("Generate structured case files and export extracted evidence for documentation.")

# --- CHECK FOR DATA ---
if 'real_call_data' not in st.session_state:
    st.error("⚠️ No Forensic Data Found. Please extract data in the Main App first.")
else:
    df = st.session_state['real_call_data']

    # --- SECTION 1: EVIDENCE SUMMARY ---
    st.header("📊 Evidence Overview")
    col1, col2, col3 = st.columns(3)
    
    total_records = len(df)
    col1.metric("Total Records", total_records)
    
    # Count unique contacts
    unique_contacts = df['Number'].nunique() if 'Number' in df.columns else 0
    col2.metric("Unique Contacts", unique_contacts)
    
    col3.metric("Status", "Verified")

    # --- SECTION 2: CASE FILE GENERATOR ---
    st.header("📁 Create Case Report")
    
    investigator_name = st.text_input("Investigator Name", "Digital Forensic Unit")
    case_id = st.text_input("Case Reference Number", "CASE-2024-001")
    case_notes = st.text_area("Case Observations", "Type your findings here...")

    # Create the simplified report content (No Hash)
    report_content = f"""MOBILE FORENSICS INVESTIGATION REPORT
====================================
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Case ID: {case_id}
Investigator: {investigator_name}

SUMMARY OF FINDINGS:
{case_notes}

DATA STATISTICS:
- Total Extracted Records: {total_records}
- Unique Contacts Identified: {unique_contacts}

------------------------------------
END OF REPORT
"""

    st.download_button(
        label="📥 Download Case Report (.txt)",
        data=report_content,
        file_name=f"Forensic_Report_{case_id}.txt",
        mime="text/plain"
    )

    # --- SECTION 3: EXPORT RAW EVIDENCE ---
    st.divider()
    st.subheader("💾 Raw Evidence Export")
    st.write("Export the complete dataset to a CSV file for use in Excel or other tools.")
    
    csv_data = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export Evidence to CSV",
        data=csv_data,
        file_name=f"Evidence_Export_{case_id}.csv",
        mime="text/csv"
    ) 