# app.py
import streamlit as st
import requests
import json
from datetime import datetime

# Page Config
st.set_page_config(page_title="Chitti PNR Tracker", page_icon="🚂", layout="centered")

# Dark Mode
st.markdown("""
<style>
    .main {background-color: #0E1117;}
    .stButton>button {background-color: #FF4B4B; color: white;}
</style>
""", unsafe_allow_html=True)

st.title("🤖 Chitti Train PNR Tracker")
st.markdown("**Multiple PNR | History | Dark Mode**")

# Session State for History
if "history" not in st.session_state:
    st.session_state.history = []

# Sidebar
with st.sidebar:
    st.header("Options")
    mode = st.radio("Theme", ["Dark", "Light"], horizontal=True)
    if st.button("Clear History"):
        st.session_state.history = []
        st.success("History cleared!")

# Main Input
pnr_input = st.text_input("Enter PNR Number (10 digits)", max_chars=10, placeholder="e.g. 4336897191")

col1, col2 = st.columns(2)
with col1:
    if st.button("Check PNR", type="primary", use_container_width=True):
        if len(pnr_input) == 10 and pnr_input.isdigit():
            with st.spinner("Checking PNR..."):
                try:
                    response = requests.get(
                        f"https://api.indianrail.gov.in/api/v1/pnr/status?pnrNumber={pnr_input}", 
                        timeout=12
                    )
                    if response.status_code == 200:
                        data = response.json()
                        if data.get("status") == "SUCCESS":
                            st.success(f"✅ PNR: {pnr_input}")
                            st.write(f"**Train:** {data['trainNumber']} - {data['trainName']}")
                            st.write(f"**From:** {data['fromStation']} → **To:** {data['toStation']}")
                            st.write(f"**Date:** {data['dateOfJourney']}")
                            st.write(f"**Current Status:** {data.get('currentStatus', 'N/A')}")

                            st.subheader("Passenger Status")
                            for pax in data.get("passengerList", []):
                                st.write(f"Passenger {pax['passengerNo']}: **{pax['currentStatus']}**")
                            
                            # Save to history
                            st.session_state.history.append({
                                "pnr": pnr_input,
                                "time": datetime.now().strftime("%d-%m-%Y %H:%M"),
                                "status": data.get('currentStatus', 'N/A')
                            })
                        else:
                            st.error("Invalid PNR or No Data")
                    else:
                        st.warning("API Busy. Try again later.")
                except:
                    st.error("Network Error. ConfirmTkt / IRCTC-ல பாரு")
        else:
            st.error("10 digit PNR number மட்டும் போடு!")

with col2:
    if st.button("Add to Multiple", use_container_width=True):
        st.info("Multiple PNR support வரும் (Next version-ல)")

# History Section
if st.session_state.history:
    st.subheader("📜 Recent Checks")
    for item in reversed(st.session_state.history[-10:]):  # Last 10 only
        st.write(f"**{item['pnr']}** → {item['status']} | {item['time']}")

st.caption("Made by Chitti 🤖 | Indian Railways PNR Checker")