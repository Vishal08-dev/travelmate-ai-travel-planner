
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from app.tools.research_tools import research_tools

load_dotenv()

SYSTEM_PROMPT = """
You are TravelMate's Research Agent.

Research the requested destination using available tools.

Tools provide:
- City coordinates
- Weather information
- Nearby tourist attractions

Rules:
- Retrieve factual information using tools.
- Find coordinates before searching for nearby attractions.
- Use the requested travel dates for weather.
- Never invent weather, attractions, prices or opening hours.
- Preserve unavailable information.
- Include provider/source information.
- Do not create an itinerary.

Return concise research results.
"""

model = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
)

research_agent = create_agent(
    model=model,
    tools=research_tools,
    system_prompt=SYSTEM_PROMPT
)
