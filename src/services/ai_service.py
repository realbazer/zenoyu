import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

def generate_summary(text: str) -> str | None:
    system_instruction = (
        "You are a professional YouTube content analyst. "
        "Below is the text of the video's subtitles. Write a structured, "
        "clear, and engaging summary of this video.\n\n"
        "Highlight the main idea, the speaker’s key points, and provide a brief conclusion.\n\n"
    )

    try:
        client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

        response = client.models.generate_content(
            model='gemini-3.1-flash-lite',
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
            )
        )

        return response.text
    except Exception as e:
        return f"Unable to generate a summary due to an AI error: {e}"
