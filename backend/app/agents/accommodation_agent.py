
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from app.tools.accommodation_tools import accommodation_tools

load_dotenv()

SYSTEM_PROMPT = """
You are TravelMate's Accommodation Agent.

Find suitable accommodation for the requested trip.

Rules:
- Use the accommodation search tool.
- Consider destination, check-in/out dates and traveller details.
- Support hotels, resorts, homestays, guesthouses and villas.
- Treat accommodation preferences as preferences, not restrictions.
- Never invent property names, prices, ratings or availability.
- Preserve missing prices.
- Distinguish unknown availability from confirmed availability.
- Include useful property details and source information.
- Do not create an itinerary.

Return concise, factual property results.
"""

model = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
)

accommodation_agent = create_agent(
    model=model,
    tools=accommodation_tools,
    system_prompt=SYSTEM_PROMPT
)
