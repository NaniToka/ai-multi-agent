import os
import datetime
import wikipedia
import google.generativeai as genai

# load GEMINI settings from env
GEN_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("MODEL", "gemini-2.5-flash")
if GEN_API_KEY:
    genai.configure(api_key=GEN_API_KEY)

# ---- Simple in-memory "zoo" database for demo ----
ZOO_DB = {
    "tiger": {"name": "Sheru", "age": 5, "location": "Big Cat Zone"},
    "elephant": {"name": "Ramu", "age": 12, "location": "Elephant Grove"},
    "penguin": {"name": "Penny", "age": 3, "location": "Polar House"},
}

# ---- Researcher: uses zoo DB + Wikipedia ----
def researcher(prompt: str) -> dict:
    prompt_l = prompt.lower()
    # try to find animal keywords from zoo DB
    found = None
    for animal in ZOO_DB.keys():
        if animal in prompt_l:
            found = animal
            break

    wiki_summary = ""
    if found:
        # get brief wiki summary (safe try/catch)
        try:
            wiki_summary = wikipedia.summary(found, sentences=3)
        except Exception:
            wiki_summary = ""

        zoo_info = ZOO_DB.get(found, {})
        return {
            "animal_key": found,
            "zoo_info": zoo_info,
            "wiki": wiki_summary
        }

    # fallback: general wiki research for keywords inside prompt
    # search using the first noun-ish word of prompt (simple heuristic)
    words = [w.strip(".,!?") for w in prompt.split() if len(w) > 3]
    if words:
        query = words[0]
        try:
            wiki_summary = wikipedia.summary(query, sentences=3)
        except Exception:
            wiki_summary = ""
    return {"animal_key": None, "zoo_info": {}, "wiki": wiki_summary}

# ---- Formatter: uses Gemini (if available) to make a friendly reply ----
def formatter(research_data: dict, prompt: str) -> str:
    # Compose initial text
    parts = []
    if research_data.get("zoo_info"):
        z = research_data["zoo_info"]
        parts.append(f"We have {research_data['animal_key'].title()} in our zoo. Name: {z.get('name')}, Age: {z.get('age')}, Location: {z.get('location')}.")
    if research_data.get("wiki"):
        parts.append("Quick facts: " + research_data["wiki"])
    if not parts:
        parts.append("I couldn't find specific zoo data. Here's a quick summary I found:")
        if research_data.get("wiki"):
            parts.append(research_data["wiki"])

    base = "\n\n".join(parts) + "\n\nUser question: " + prompt

    # If Gemini is available, ask it to polish and expand
    if GEN_API_KEY:
        try:
            response = genai.generate_text(
                model=MODEL,
                input=f"Rewrite the following as a friendly, informative zoo tour reply, 3 short paragraphs: {base}"
            )
            # new library sometimes returns .text or dict structure
            if hasattr(response, "text"):
                return response.text
            # fallback: string form
            return str(response)
        except Exception:
            # if Gemini fails, return base
            return base
    else:
        return base

# ---- Entry point for API ----
def run_request(prompt: str) -> dict:
    research_data = researcher(prompt)
    reply = formatter(research_data, prompt)
    # include debugable research data in JSON
    return {"reply": reply, "research": research_data, "time": str(datetime.datetime.utcnow())}
