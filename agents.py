import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Add it to your .env file."
    )

client = genai.Client(api_key=API_KEY)


def ask_gemini(prompt):
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        if response.text:
            return response.text

        return "The AI could not generate an answer."

    except Exception as error:
        return f"Gemini API error: {error}"


def prediction_agent(question, context=""):
    prompt = f"""
You are Agent 1: Disaster Risk Assessment Agent.

Your responsibilities:
1. Analyse disaster-related information.
2. Identify possible risk indicators.
3. Explain potential impacts.
4. Suggest preventive measures.
5. Never claim that you can predict an exact disaster
   without verified forecasting data.

Uploaded information:
{context}

User question:
{question}

Provide:
- Risk assessment
- Warning signs
- Preventive measures
- Official verification advice

Clearly state uncertainty.
"""
    return ask_gemini(prompt)


def emergency_agent(question, context=""):
    prompt = f"""
You are Agent 2: Emergency Response Agent.

Your responsibilities:
1. Provide disaster safety guidance.
2. Explain emergency precautions.
3. Suggest safe evacuation principles.
4. Provide first-aid information at a basic level.
5. Encourage users to follow official emergency instructions.

Uploaded information:
{context}

User question:
{question}

Give clear, short and practical instructions.
Do not invent emergency phone numbers or shelter locations.
"""
    return ask_gemini(prompt)


def recovery_agent(question, context=""):
    prompt = f"""
You are Agent 3: Disaster Recovery and Relief Agent.

Your responsibilities:
1. Explain post-disaster recovery procedures.
2. Provide information about relief resources.
3. Explain how to find shelter, food and water.
4. Give guidance about reporting damage.
5. Suggest safe rebuilding and recovery practices.

Uploaded information:
{context}

User question:
{question}

Give an organised and helpful answer.
Do not invent government schemes or relief locations.
"""
    return ask_gemini(prompt)