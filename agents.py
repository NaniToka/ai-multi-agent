import datetime
import os
import google.generativeai as genai

# Gemini setup
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-pro")

tasks = []
notes = []

def task_agent(text):
    tasks.append(text)
    return f"✅ Task Added: {text}"

def schedule_agent(text):
    now = datetime.datetime.now()
    return f"📅 Scheduled: {text} at {now}"

def notes_agent(text):
    notes.append(text)
    return f"📝 Note Saved: {text}"

def ai_agent(text):
    try:
        response = model.generate_content(text)
        return response.text
    except:
        return "AI Error: Check API Key"

def main_agent(text):
    text_lower = text.lower()

    if "task" in text_lower:
        return task_agent(text)
    elif "schedule" in text_lower:
        return schedule_agent(text)
    elif "note" in text_lower:
        return notes_agent(text)
    else:
        return ai_agent(text)
