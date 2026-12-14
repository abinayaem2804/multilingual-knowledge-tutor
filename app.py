import streamlit as st
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

st.set_page_config(page_title="Multilingual Tutor", page_icon="🎓")

st.markdown(
    "<h1 style='text-align: center;'>🎓 Multilingual Knowledge Tutor</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 18px;'>Learn any concept in English, Tamil and Tanglish</p>",
    unsafe_allow_html=True
)
st.divider()

mode = st.radio(
    "What do you want?",
    ["Explain a concept", "Course roadmap"],
    horizontal=True
)

language = st.selectbox(
    "Select language",
    ["English", "Tamil", "Tanglish"]
)

concept = st.text_input("Enter any concept (example: Deadlock, Photosynthesis, Diabetes)")

language_rules = {
    "English": "Write the whole answer in pure English only. Do not use any Tamil words or Tamil letters.",
    "Tamil": "Write the whole answer in pure Tamil using Tamil script only. Do not write Tamil words in English letters. For technical terms, write the term in Tamil script and put the English word in brackets once.",
    "Tanglish": "Write the answer in Tanglish, which means Tamil language written using English letters only. Example style: 'Polymorphism na oru object pala vazhiyila behave panradhu.' Do not use Tamil script."
}


def ask_gemini(prompt):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text


if st.button("Explain"):
    if concept.strip() == "":
        st.warning("Please enter a concept first.")
    elif mode == "Course roadmap":
        prompt = f"""Create a learning roadmap for the course or subject "{concept}".

Language rule for all text values: {language_rules[language]}
Keep the JSON keys in English.

Return ONLY valid JSON in exactly this format:
{{"title": "roadmap title", "stages": [{{"step": 1, "name": "stage name", "level": "Beginner", "time": "2-3 weeks", "topics": ["topic 1", "topic 2"], "practice": ["practice 1", "practice 2"]}}]}}

Rules:
- Use 5 to 7 stages, from beginner to advanced.
- Give 3 to 5 topics and 2 practice ideas in each stage.
- Do not invent facts.
"""
        with st.spinner("Building your roadmap..."):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
        st.session_state["roadmap"] = json.loads(response.text)
    else:
        prompt = f"""You are a friendly tutor for students.
Explain the concept "{concept}".

Language rule: {language_rules[language]}

Other rules:
- Use simple words, a short real-life example, and 3 to 5 key points.
- If you are not sure about something, say so. Do not invent facts.
- Do not end with offers like "ask me" or "let me know". Just finish the explanation.
"""
        with st.spinner("Thinking..."):
            text = ask_gemini(prompt)
        st.session_state["explanation"] = {"topic": concept, "text": text}

if mode == "Course roadmap" and "roadmap" in st.session_state:
    data = st.session_state["roadmap"]
    colors = ["#22c55e", "#3b82f6", "#a855f7", "#f97316", "#ec4899", "#14b8a6", "#eab308"]

    st.markdown(
        f"<h2 style='text-align: center;'>🗺️ {data['title']}</h2>",
        unsafe_allow_html=True
    )

    for i, stage in enumerate(data["stages"]):
        color = colors[i % len(colors)]
        topics = "".join(f"<li>{t}</li>" for t in stage["topics"])
        practice = "".join(f"<li>{p}</li>" for p in stage["practice"])
        card = (
            f"<div style='border-left: 8px solid {color}; background: {color}22; padding: 16px; border-radius: 12px;'>"
            f"<h3 style='color: {color}; margin: 0;'>STEP {stage['step']} · {stage['name']}</h3>"
            f"<p>🎯 <b>{stage['level']}</b> &nbsp;&nbsp; ⏱️ <b>{stage['time']}</b></p>"
            f"<p><b>📚 Topics</b></p><ul>{topics}</ul>"
            f"<p><b>🛠️ Practice</b></p><ul>{practice}</ul>"
            "</div>"
        )
        st.markdown(card, unsafe_allow_html=True)
        if i < len(data["stages"]) - 1:
            st.markdown("<h2 style='text-align: center;'>⬇️</h2>", unsafe_allow_html=True)

    all_topics = []
    for stage in data["stages"]:
        for t in stage["topics"]:
            all_topics.append(t)

    st.divider()
    st.subheader("📖 Learn a topic")
    chosen_topic = st.selectbox("Pick a topic from the roadmap", all_topics)

    if st.button("Explain this topic"):
        topic_prompt = f"""You are a friendly tutor for students.
Explain the topic "{chosen_topic}" which is part of learning "{data['title']}".

Language rule: {language_rules[language]}

Other rules:
- Use simple words, a short real-life example, and 3 to 5 key points.
- If you are not sure about something, say so. Do not invent facts.
- Do not end with offers like "ask me" or "let me know". Just finish the explanation.
"""
        with st.spinner("Thinking..."):
            text = ask_gemini(topic_prompt)
        st.session_state["explanation"] = {"topic": chosen_topic, "text": text}

if "explanation" in st.session_state:
    topic = st.session_state["explanation"]["topic"]
    text = st.session_state["explanation"]["text"]

    st.divider()
    st.subheader(f"📘 {topic}")
    st.markdown(text)

    st.subheader("💬 Not understood something?")
    doubt = st.text_input("Type what you did not understand")

    if st.button("Ask"):
        if doubt.strip() == "":
            st.warning("Please type your doubt first.")
        else:
            doubt_prompt = f"""You are a friendly tutor for students.
A student read this explanation about "{topic}":

{text}

The student did not understand this: "{doubt}"

Language rule: {language_rules[language]}

Rules:
- Answer only the student's doubt, using simpler words and a new example.
- Keep the answer short.
- If you are not sure about something, say so. Do not invent facts.
- Do not end with offers like "ask me" or "let me know". Just finish the answer.
"""
            with st.spinner("Thinking..."):
                answer = ask_gemini(doubt_prompt)
            st.markdown(answer)