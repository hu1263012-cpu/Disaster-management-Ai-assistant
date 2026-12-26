import streamlit as st

from agents import (
    prediction_agent,
    emergency_agent,
    recovery_agent
)

from knowledge import (
    save_uploaded_file,
    retrieve_information,
    get_all_documents
)

from voice import transcribe_audio, speak_text


st.set_page_config(
    page_title="AI Disaster Management",
    page_icon="🚨",
    layout="wide"
)


# -------------------------------
# SESSION STATE
# -------------------------------

if "question" not in st.session_state:
    st.session_state.question = ""

if "answer" not in st.session_state:
    st.session_state.answer = ""


# -------------------------------
# HEADER
# -------------------------------

st.title("🚨 AI Disaster Management System")

st.markdown(
    "### Smart Multi-Agent Disaster Management Assistant"
)

st.write(
    "Get disaster information, emergency guidance, "
    "recovery assistance and answers from uploaded documents."
)

st.warning(
    "This application is an informational assistant. "
    "Always follow verified government alerts and emergency services."
)


# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Home",
        "Disaster Prediction Agent",
        "Emergency Response Agent",
        "Recovery Agent",
        "AI Voice Assistant",
        "Upload Disaster Data",
        "Ask Uploaded Data"
    ]
)


# -------------------------------
# AGENT FUNCTIONS
# -------------------------------

agents = {
    "Disaster Prediction Agent": prediction_agent,
    "Emergency Response Agent": emergency_agent,
    "Recovery Agent": recovery_agent
}


def display_agent(agent_name):
    st.header(agent_name)

    question = st.text_area(
        "Enter your disaster-related question",
        key="question_" + agent_name
    )

    if st.button("Get AI Answer", key="button_" + agent_name):
        if not question.strip():
            st.warning("Please enter a question.")
            return

        with st.spinner("AI is generating your answer..."):
            context = retrieve_information(question)

            answer = agents[agent_name](
                question,
                context
            )

        st.session_state.answer = answer

        st.subheader("AI Response")
        st.write(answer)

        if context:
            st.caption(
                "Relevant information from uploaded documents "
                "was provided to the AI."
            )
        else:
            st.info(
                "No matching uploaded information was found. "
                "The answer may use the model's general knowledge."
            )


# -------------------------------
# HOME
# -------------------------------

if page == "Home":

    st.header("Welcome to Smart Disaster Management")

    st.write(
        "Our AI-powered system helps people understand "
        "disaster risks, emergency precautions and recovery."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("AI Agents", "3")
    col2.metric("Voice Assistant", "Active")
    col3.metric(
        "Uploaded Documents",
        len(get_all_documents())
    )

    st.subheader("Available Services")

    st.markdown("""
    - 🌦️ Disaster Risk Assessment
    - 🚨 Emergency Response Guidance
    - 🏥 Recovery and Relief Assistance
    - 🎙️ AI Voice Assistant
    - 📁 Upload Disaster Management Documents
    - 💬 Ask Questions Using Uploaded Data
    """)


# -------------------------------
# AGENT 1
# -------------------------------

elif page == "Disaster Prediction Agent":

    display_agent("Disaster Prediction Agent")


# -------------------------------
# AGENT 2
# -------------------------------

elif page == "Emergency Response Agent":

    display_agent("Emergency Response Agent")


# -------------------------------
# AGENT 3
# -------------------------------

elif page == "Recovery Agent":

    display_agent("Recovery Agent")


# -------------------------------
# VOICE ASSISTANT
# -------------------------------

elif page == "AI Voice Assistant":

    st.header("🎙️ AI Voice Assistant")

    st.write(
        "Record your question and let Gemini understand "
        "your speech."
    )

    audio = st.audio_input("Record your question")

    if st.button("Convert Voice to Text"):

        if audio is None:
            st.warning("Please record your voice first.")

        else:
            with st.spinner("Understanding your voice..."):

                transcription = transcribe_audio(audio)

            if transcription.startswith("Voice recognition error:"):
                st.error(transcription)
            else:
                st.session_state.question = transcription

    st.text_area(
        "Your question",
        key="question"
    )

    if st.button("Ask AI Assistant"):

        question = st.session_state.question.strip()

        if not question:
            st.warning("Please enter or record a question.")

        else:
            with st.spinner("Generating AI response..."):

                context = retrieve_information(question)

                answer = emergency_agent(
                    question,
                    context
                )

            st.session_state.answer = answer

    if st.session_state.answer:

        st.subheader("AI Voice Assistant Response")

        st.write(st.session_state.answer)

        speak_text(st.session_state.answer)


# -------------------------------
# DOCUMENT UPLOAD
# -------------------------------

elif page == "Upload Disaster Data":

    st.header("📁 Upload Disaster Management Data")

    st.write(
        "Upload PDF, DOCX or TXT files containing "
        "disaster management information."
    )

    uploaded_files = st.file_uploader(
        "Choose documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if st.button("Upload Documents"):

        if not uploaded_files:
            st.warning("Please select at least one document.")

        else:

            successful = 0

            for uploaded_file in uploaded_files:

                try:
                    if uploaded_file.size > 10 * 1024 * 1024:
                        st.error(
                            f"{uploaded_file.name} exceeds 10 MB."
                        )
                        continue

                    path = save_uploaded_file(uploaded_file)

                    st.success(
                        f"Uploaded: {uploaded_file.name}"
                    )

                    successful += 1

                except Exception as error:
                    st.error(
                        f"Could not upload "
                        f"{uploaded_file.name}: {error}"
                    )

            st.info(
                f"{successful} document(s) uploaded successfully."
            )

    st.subheader("Available Documents")

    documents = get_all_documents()

    if documents:
        for document in documents:
            st.write("📄 " + document["name"])
    else:
        st.info("No documents uploaded yet.")


# -------------------------------
# ASK UPLOADED DATA
# -------------------------------

elif page == "Ask Uploaded Data":

    st.header("💬 Ask Questions From Uploaded Documents")

    st.write(
        "Ask questions based on the disaster management "
        "documents uploaded by the administrator."
    )

    question = st.text_input(
        "Enter your question"
    )

    if st.button("Search and Generate Answer"):

        if not question.strip():
            st.warning("Please enter your question.")

        else:

            with st.spinner("Searching documents and asking Gemini..."):

                context = retrieve_information(question)

                if context:
                    prompt = f"""
You are a disaster management knowledge assistant.

Answer the question using the supplied documents.

Rules:
- Prefer information in the supplied documents.
- Never invent facts or emergency contacts.
- If the documents do not contain the answer,
  clearly say that the information is unavailable.
- Explain uncertainty.
- Follow official safety guidance.

DOCUMENT INFORMATION:
{context}

QUESTION:
{question}
"""

                    from agents import ask_gemini

                    answer = ask_gemini(prompt)

                else:
                    answer = (
                        "No relevant information was found "
                        "in the uploaded documents. "
                        "Please upload relevant disaster "
                        "management material."
                    )

            st.subheader("Answer")
            st.write(answer)

            if context:
                st.caption("Answer generated using uploaded documents.")


# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption(
    "AI Disaster Management System | "
    "Powered by Google Gemini | "
    "Educational Project"
)