# 🛡️ Mobile Forensics Investigation Tool (MFIT)

> **A prototype digital forensics dashboard built for [Insert Hackathon Name]**

![Status](https://img.shields.io/badge/Status-Prototype-orange) ![Python](https://img.shields.io/badge/Built%20With-Python%20%7C%20Streamlit-blue)

## 👋 What is this?

Hey! This is **MFIT**, a project we built to tackle the "Mobile Forensics" challenge.

The problem we're solving is simple: **Data extraction from modern phones is hard.** Real forensic tools are expensive and complicated. We wanted to build a lightweight, open-source dashboard that a first responder could use to quickly pull evidence, flag suspicious messages, and generate a report without needing a degree in computer science.

## 🚀 What it actually does

We focused on the 5 key deliverables fr	om the problem statement:

1.  **Extracts Data:** Pulls installed apps, call logs, and SMS messages using ADB (Android Debug Bridge).
2.  **Finds the Bad Stuff:** We wrote some logic to scan for malware names (like "spy" or "keylogger") and suspicious texts (like "OTP" or "Bank").
3.  **Timeline Reconstruction:** It looks at the file system to see what was renamed, modified, or opened in the last 24 hours.
4.  **Report Generation:** Clicks a button to generate a PDF case file with CSV evidence file.
5.  **Secure Viewer:** The whole UI is read-only. We don't send any "write" commands to the phone, preserving the chain of custody.

---

## 🛠️ How we built it

We kept the stack simple so it's easy to run:

* **Frontend:** [Streamlit](https://streamlit.io/) (It let us build the UI purely in Python).
* **Backend:** Python `subprocess` library (To talk to the phone via ADB commands).
* **Data:** Pandas (For organizing the logs into tables).
* **PDFs:** FPDF library.

---

## 💻 Getting it running

You can get this running on your laptop in about 5 minutes.

### 1. Prerequisites
* You need **Python** installed.
* You need **ADB** (Android Debug Bridge) set up on your system.
    * *Windows users:* Download platform-tools and put this code in that folder.
* An Android phone with **USB Debugging enabled**.

### 2. Installation
Clone this repo (or just download the files):
```bash
git clone [https://github.com/your-username/mfit-forensics.git](https://github.com/your-username/mfit-forensics.git)
cd mfit-forensics

Install the libraries:

Bash:
pip install streamlit pandas fpdf

### 3.Run it!

Bash:
python -m streamlit run forensics_tool.py

Main file name is forensics_tool.py
other files should be in a folder named pages which should be in the size folder as our Main file.
This Main file and pages folder should be in a platform-tools folder(Extracted folder of ADB).
