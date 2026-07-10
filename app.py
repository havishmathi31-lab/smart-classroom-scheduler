import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Smart Classroom", layout="wide")
st.title("🏫 Smart Classroom & Timetable Scheduler")

# Save file directly in the active directory to lock slots permanently
SAVE_FILE = "timetable_data.csv"

if os.path.exists(SAVE_FILE):
    try:
        df_schedule = pd.read_csv(SAVE_FILE)
        timetable_list = df_schedule.to_dict('records')
    except:
        timetable_list = []
else:
    timetable_list = []

st.sidebar.header("🔧 Create Schedule")
teacher = st.sidebar.text_input("Teacher Name")
subject = st.sidebar.text_input("Subject")
room = st.sidebar.selectbox("Classroom", ["Room 101", "Room 102", "Lab A"])

# Updated time slots running up to 04:00 PM with structured breaks
timeslot = st.sidebar.selectbox("Time Slot", [
    "09:00 AM - 10:00 AM", 
    "10:00 AM - 11:00 AM", 
    "11:00 AM - 11:15 AM (Short Break)", 
    "11:15 AM - 12:15 PM", 
    "12:15 PM - 01:15 PM (Lunch Break)", 
    "01:15 PM - 02:15 PM", 
    "02:15 PM - 03:15 PM", 
    "03:15 PM - 04:00 PM"
])

if st.sidebar.button("Add Class"):
    if teacher and subject:
        conflict = False
        for slot in timetable_list:
            if slot['Time Slot'] == timeslot and slot['Room'] == room:
                st.sidebar.error(f"❌ {room} is already booked at {timeslot}!")
                conflict = True
                break
        
        if not conflict:
            timetable_list.append({
                "Time Slot": timeslot, "Room": room, "Subject": subject, "Teacher": teacher
            })
            pd.DataFrame(timetable_list).to_csv(SAVE_FILE, index=False)
            st.sidebar.success("✅ Class added and permanently locked!")
            st.rerun()
    else:
        st.sidebar.warning("⚠️ Please fill all fields.")

col1, col2 = st.columns(2)

with col1:
    st.header("🗓️ Current Timetable")
    if timetable_list:
        st.dataframe(pd.DataFrame(timetable_list), use_container_width=True)
        if st.button("🗑️ Reset/Clear All Bookings"):
            if os.path.exists(SAVE_FILE):
                os.remove(SAVE_FILE)
            st.rerun()
    else:
        st.info("No classes scheduled yet.")

with col2:
    st.header("⚡ Smart IoT Room Monitor")
    monitor_room = st.selectbox("Select Room to Inspect", ["Room 101", "Room 102", "Lab A"])
    is_busy = any(slot['Room'] == monitor_room for slot in timetable_list)
    
    if is_busy:
        st.subheader(f"🟢 {monitor_room} status: ACTIVE")
        st.metric(label="AC / Temperature", value="22°C (Cooling)")
        st.success("💡 Automation: Lights & Projector are powered ON")
    else:
        st.subheader(f"🔴 {monitor_room} status: EMPTY")
        st.metric(label="AC / Temperature", value="Off")
        st.error("🌑 Automation: Standby Mode (Power Saved)")