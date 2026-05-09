# # import os
# # from dotenv import load_dotenv
# # from google import genai

# # load_dotenv()

# # client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# # def generate_draft(
# #     original_email: str, sender: str, subject: str, tone: str = "formal"
# # ):

# #     tone_guide = {
# #         "formal": "professional and formal",
# #         "concise": "brief and to the point",
# #         "friendly": "warm and friendly",
# #     }

# #     prompt = f"""
# # You are an email assistant. Generate a reply to the following email.

# # Tone: {tone_guide.get(tone, 'professional and formal')}

# # Original Email:
# # From: {sender}
# # Subject: {subject}
# # Body: {original_email}

# # Write ONLY the email reply body. No subject line.
# # Keep it natural and human-sounding.
# # """

# #     response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
# #     return response.text

# import os
# from dotenv import load_dotenv
# from google import genai

# load_dotenv()

# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# def generate_draft(original_email: str, sender: str, subject: str, tone: str = "professional"):

#     tone_guide = {
#         "professional": "highly professional, courteous and business-appropriate",
#         "formal": "professional and formal",
#         "concise": "brief and to the point",
#         "friendly": "warm and friendly"
#     }

#     prompt = f"""
# You are a professional email assistant representing Velram.
# Generate a reply to the following email.

# Tone: {tone_guide.get(tone, 'highly professional, courteous and business-appropriate')}

# Rules:
# - Always start with a proper greeting
# - Be professional and courteous
# - Keep it concise but complete
# - End with "Best regards, Velram"
# - Do NOT include subject line
# - Sound like a real human professional

# Original Email:
# From: {sender}
# Subject: {subject}
# Body: {original_email}

# Write ONLY the email reply body.
# """

#     response = client.models.generate_content(
#         model="gemini-2.0-flash-lite",
#         contents=prompt
#     )
#     return response.text

import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_draft(
    original_email: str, sender: str, subject: str, tone: str = "professional"
):

    tone_guide = {
        "professional": "highly professional, courteous and business-appropriate",
        "formal": "professional and formal",
        "concise": "brief and to the point",
        "friendly": "warm and friendly",
    }

    prompt = f"""You are a professional email assistant representing Velram.
Generate a reply to the following email.

Tone: {tone_guide.get(tone, 'highly professional, courteous and business-appropriate')}

Rules:
- Always start with a proper greeting
- Be professional and courteous
- Keep it concise but complete
- End with "Best regards, Velram"
- Do NOT include subject line
- Sound like a real human professional

Original Email:
From: {sender}
Subject: {subject}
Body: {original_email}

Write ONLY the email reply body."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )

    return response.choices[0].message.content
