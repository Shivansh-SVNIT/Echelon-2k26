import streamlit as st
import pandas as pd
import subprocess
import re
from datetime import datetime

# --- 1. CONFIG & PARSER ---
st.set_page_config(page_title="Mobile Forensics Tool", layout="wide", page_icon="🛡️")

def generic_parser(raw_text, fields, type_mapping=None):
    rows = []
    entries = re.split(r'Row: \d+', raw_text)
    for entry in entries:
        if not entry.strip(): continue
        data = {}
        for i, field in enumerate(fields):
            if i < len(fields) - 1:
                next_field = fields[i+1]
                pattern = f"{field}=(.*?)(?=, {next_field}=|$)"
            else:
                pattern = f"{field}=(.*)"
            match = re.search(pattern, entry, re.DOTALL)
            if match:
                val = match.group(1).strip().strip("'").strip('"')
                if field == 'type' and type_mapping:
                    data['Call Type'] = type_mapping.get(val, f"Unknown ({val})")
                elif field == 'date':
                    try: 
                        data['Timestamp'] = datetime.fromtimestamp(int(val)/1000).strftime('%Y-%m-%d %H:%M:%S')
                    except: 
                        data['Timestamp'] = val
                else:
                    data[field.capitalize()] = val if val != "null" else "Unknown"
        if data: rows.append(data)
    return pd.DataFrame(rows)

# --- 2. DEVICE CONNECTION LOGIC ---
def get_device_info():
    try:
        raw_devices = subprocess.check_output(["adb", "devices", "-l"]).decode("utf-8").strip()
        lines = raw_devices.splitlines()
        if len(lines) <= 1: return None, "No device connected."
        
        device_line = lines[1]
        serial = device_line.split()[0]
        state = device_line.split()[1]
        
        if state == "unauthorized":
            return serial, "Unauthorized (Check phone screen)"
        
        model = subprocess.check_output(["adb", "-s", serial, "shell", "getprop", "ro.product.model"]).decode("utf-8").strip()
        brand = subprocess.check_output(["adb", "-s", serial, "shell", "getprop", "ro.product.manufacturer"]).decode("utf-8").strip()
        return serial, f"{brand.upper()} {model} ({serial})"
    except:
        return None, "ADB Error: Ensure ADB is in your System Path"

# --- 3. UI LAYOUT ---
st.title("🛡️ Mobile Forensics: Extraction Module")

with st.sidebar:
    st.header("Connection Monitor")
    if st.button("🔄 Refresh Device"):
        st.rerun()
    
    serial, info = get_device_info()
    if serial and "Unauthorized" not in info:
        st.success(f"**Connected:** {info}")
    else:
        st.error(f"**Status:** {info}")

tabs = st.tabs(["📞 Call Logs", "💬 Messages", "📱 App Data", "📍 Location"])

# --- TAB 1: CALL LOGS ---
with tabs[0]:
    st.header("Call Log Extraction")
    if serial:
        if st.button("🚀 Extract Call Logs"):
            cmd = f"adb -s {serial} shell content query --uri content://call_log/calls --projection number:date:duration:type:name"
            try:
                raw_data = subprocess.check_output(cmd.split()).decode("utf-8")
                type_map = {'1': 'Incoming', '2': 'Outgoing', '3': 'Missed', '4': 'Voicemail'}
                
                df = generic_parser(raw_data, ['number', 'date', 'duration', 'type', 'name'], type_map)
                
                if not df.empty:
                    # Frequency count for calls
                    call_counts = df['Number'].value_counts()
                    df['Frequency (Total)'] = df['Number'].map(call_counts)

                    st.session_state['real_call_data'] = df
                    
                    st.write("### Extracted Data with Frequency Analysis")
                    st.dataframe(df, use_container_width=True)
                    
                    st.subheader("🏆 Top Frequent Contacts")
                    summary = df[['Number', 'Frequency (Total)']].drop_duplicates().sort_values(by='Frequency (Total)', ascending=False)
                    st.table(summary.head(5))
                    st.success(f"Extracted {len(df)} records.")
                else:
                    st.warning("No call log data found.")
            except Exception as e: 
                st.error(f"Call Log Error: {e}")

# --- TAB 2: MESSAGES ---
with tabs[1]:
    st.header("SMS Extraction")
    if serial:
        if st.button("🚀 Extract Messages"):
            cmd = f"adb -s {serial} shell content query --uri content://sms/ --projection address:date:body:type"
            try:
                raw_data = subprocess.check_output(cmd.split()).decode("utf-8")
                msg_types = {'1': 'Received', '2': 'Sent'}
                df = generic_parser(raw_data, ['address', 'date', 'body', 'type'], msg_types)
                
                if not df.empty:
                    # Frequency count for SMS
                    msg_counts = df['Address'].value_counts()
                    df['Msg Frequency'] = df['Address'].map(msg_counts)
                    
                    st.write("### Extracted Messages with Frequency Analysis")
                    st.dataframe(df, use_container_width=True)
                    
                    st.subheader("🏆 Top Message Contacts")
                    msg_summary = df[['Address', 'Msg Frequency']].drop_duplicates().sort_values(by='Msg Frequency', ascending=False)
                    st.table(msg_summary.head(5))
                else:
                    st.warning("No message data found.")
            except Exception as e:
                st.error(f"SMS Error: {e}")

# --- TAB 3: APP DATA ---
with tabs[2]:
    st.header("App Inventory")
    if serial:
        if st.button("🚀 List Third-Party Apps"):
            cmd = f"adb -s {serial} shell pm list packages -3"
            try:
                raw = subprocess.check_output(cmd.split()).decode("utf-8")
                apps = [line.replace("package:", "") for line in raw.splitlines()]
                st.dataframe(pd.DataFrame(apps, columns=["Package ID"]), use_container_width=True)
            except Exception as e: 
                st.error(f"App Inventory Error: {e}")

# --- UPDATED TAB 4: DEEP GPS EXTRACTION ---
with tabs[3]:
    st.header("📍 Advanced Location Extraction")
    if serial:
        if st.button("🛰️ Run Deep GPS Scan"):
            try:
                # Method 1: Standard Fused Location (Most Accurate)
                cmd = f"adb -s {serial} shell dumpsys location"
                raw = subprocess.check_output(cmd.split()).decode("utf-8")
                
                # Broad pattern to catch different Android versions
                # Looks for: lat/lon, Latitude/Longitude, or Location[gps ...]
                pattern = r"Location\[(?:gps|network|fused|hms)\s+([\d.-]+)[,\s]+([\d.-]+)"
                matches = re.findall(pattern, raw)

                # Method 2: If Method 1 fails, check the 'Last Known' specifically
                if not matches:
                    cmd_last = f"adb -s {serial} shell dumpsys location | grep 'last known'"
                    # (Note: Use 'findstr' instead of 'grep' if you are on Windows)
                    raw_last = subprocess.check_output(cmd_last.split()).decode("utf-8")
                    matches = re.findall(r"([\d.-]+),([\d.-]+)", raw_last)

                if matches:
                    loc_df = pd.DataFrame(matches, columns=['lat', 'lon'])
                    loc_df = loc_df.apply(pd.to_numeric, errors='coerce').dropna()

                    st.success(f"Extracted {len(loc_df)} GPS coordinates.")
                    st.map(loc_df) # Streamlit requires 'lat' and 'lon'
                    
                    st.subheader("Forensic Specifications")
                    st.dataframe(loc_df, use_container_width=True)
                else:
                    st.warning("No coordinates found in system cache.")
                    st.info("💡 **Tip:** Open Google Maps on the phone for 5 seconds to force a GPS lock, then try again.")
            except Exception as e:
                st.error(f"Extraction Error: {e}")