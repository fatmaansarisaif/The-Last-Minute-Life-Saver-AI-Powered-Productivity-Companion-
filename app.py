import streamlit as st
import google.generativeai as genai
import json

# App UI Configuration
st.set_page_config(page_title="The Last-Minute Life Saver", page_icon="⏰", layout="wide")

st.title("⏰ The Last-Minute Life Saver")
st.write("### *AI-Powered Productivity Companion for Vibe2Ship Hackathon*")
st.write("---")

# Sidebar for API Key
st.sidebar.title("🛠️ Configuration")
api_key = st.sidebar.text_input("Enter Gemini API Key:", type="password")

# System instruction
SYSTEM_PROMPT = """
You are 'The Last-Minute Life Saver' engine. Your task is to prevent missed deadlines.
Analyze the user's messy tasks, deadlines, or anxieties and output strictly a valid JSON array of structured tasks.
Do not include any conversational text, markdown formatting, or backticks outside the JSON.

JSON Format Required:
[
  {
    "task_name": "Task Title",
    "priority": "High / Medium / Low",
    "time_slot": "Suggested exact time to do this today",
    "motivation": "A sharp, highly driving, supportive sentence to push them",
    "steps": ["Step 1 (15 mins)", "Step 2 (15 mins)", "Step 3 (15 mins)"]
  }
]
"""

# Session state initialize karna taaki ticks memory mein rahein
if "tasks_data" not in st.session_state:
    st.session_state.tasks_data = None

if api_key:
    genai.configure(api_key=api_key)
    
    model = genai.GenerativeModel(
        model_name="gemini-3-flash-preview",
        generation_config={"response_mime_type": "application/json", "temperature": 0.2},
        system_instruction=SYSTEM_PROMPT
    )
    
    # Input area
    user_input = st.text_area(
        "Apne pending assignments, exams, bills, ya interviews ki details yahan likhein:",
        placeholder="Example: Mera aaj raat SQL assignment submission hai, par maine revise nahi kiya..."
    )
    
    if st.button("🔥 Generate Smart Action Plan"):
        if user_input:
            with st.spinner("AI is calculating your survival schedule..."):
                try:
                    response = model.generate_content(user_input)
                    # State mein save kar rahe hain taaki refresh par na udde
                    st.session_state.tasks_data = json.loads(response.text)
                except Exception as e:
                    st.error(f"Error loading AI Plan. Technical Details: {e}")
        else:
            st.warning("Kripya pehle apna problem or task enter karein!")

    # Agar state mein data hai, toh use display karo (is se checkbox band nahi hoga)
    if st.session_state.tasks_data:
        st.success("🎯 Here is your Action Plan! Commit to it and beat the clock.")
        
        for task in st.session_state.tasks_data:
            priority = task.get("priority", "Medium")
            color = "🔴" if priority.lower() == "high" else "🔵"
            
            with st.expander(f"{color} {task.get('task_name')} ({priority} Priority)", expanded=True):
                st.markdown(f"**⏰ Time Slot:** {task.get('time_slot')}")
                st.info(f"💡 *Coach Push:* {task.get('motivation')}")
                
                st.write("**Micro-steps Checklist (Take Action Now):**")
                for step in task.get("steps", []):
                    # Checkbox state perfectly manage hogi
                    st.checkbox(step, key=f"check_{task.get('task_name')}_{step}")
                    
else:
    st.info("👋 Submission ready! Please enter your Gemini API key in the sidebar to test the working prototype.")