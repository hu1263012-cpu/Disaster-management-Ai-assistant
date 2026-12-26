import json
import streamlit as st
import streamlit.components.v1 as components

from google.genai import types

from agents import client, MODEL


def transcribe_audio(audio_file):
    try:
        audio_bytes = audio_file.getvalue()

        response = client.models.generate_content(
            model=MODEL,
            contents=[
                "Transcribe the spoken words accurately. "
                "Return only the transcription.",
                types.Part.from_bytes(
                    data=audio_bytes,
                    mime_type=audio_file.type or "audio/wav"
                )
            ]
        )

        return response.text or "No speech detected."

    except Exception as error:
        return f"Voice recognition error: {error}"


def speak_text(text):
    safe_text = json.dumps(text)

    html = f"""
    <html>
    <body>
    <button onclick='speak()'>
        🔊 Speak Answer
    </button>

    <script>
    function speak() {{
        const text = {safe_text};

        if (!window.speechSynthesis) {{
            alert("Speech synthesis is not supported.");
            return;
        }}

        window.speechSynthesis.cancel();

        const message = new SpeechSynthesisUtterance(text);
        message.lang = "en-IN";

        window.speechSynthesis.speak(message);
    }}
    </script>
    </body>
    </html>
    """

    components.html(html, height=60)