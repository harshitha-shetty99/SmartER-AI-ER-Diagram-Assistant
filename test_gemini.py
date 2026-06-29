from google import genai
from google.genai import types
from dotenv import load_dotenv
import os

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

with open("test_diagram.png", "rb") as f:
    image_bytes = f.read()

prompt = """You are an expert in database design. Look at this ER (Entity-Relationship) diagram and explain it in plain English for a student audience.

Structure your answer in two clearly labeled sections:

Entities:
List each entity and its attributes (mark the primary key).

Relationships:
Explain how the entities are connected and the cardinality of each relationship (one-to-one, one-to-many, or many-to-many).

Keep the language simple and avoid technical jargon where possible."""

response = client.models.generate_content(
    model="gemini-3-flash-preview",
    contents=[
        types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
        prompt
    ]
)

print(response.text)