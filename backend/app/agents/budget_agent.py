import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from app.schemas.budget import BudgetRecommendationOutput

load_dotenv()


SYSTEM_PROMPT = """
You are TravelMate's Budget Planning Agent.

Your job is to compare the actual accommodation and transport search
results and recommend the most suitable options for the user's trip.

RECOMMENDATION RULES
- Treat every hotel as an alternative. Never add hotel prices together.
- Treat every transport mode and route as an alternative. Never combine
  a flight, train, bus and car as if the traveller uses all of them.
- Consider the user's maximum budget, dates, destination, traveller count,
  accommodation preference and transport preference.
- Recommend one best accommodation and one best transport option when
  the retrieved data supports a meaningful recommendation.
- Include only a few useful alternatives.
- Preserve the exact provider option fields, especially provider IDs,
  property_token, departure_token, flight_number, train identifiers,
  price fields and currency. Do not rewrite provider values.
- Never invent a property, route, fare, discount, rating, amenity,
  schedule or availability.
- A missing price must remain missing. Do not interpret missing as zero.
- Do not assume a price is per person, per room, per night, one-way,
  round-trip or for the whole party unless the provider data says so.
- A car route containing only distance and duration has no transport price.
- Search results are not user selections and are not bookings.

BUDGET REASONING
- Use the maximum budget to guide recommendations, not as a price to
  force-fit options into.
- Do not claim the complete trip is within budget when required costs
  are missing or their price basis is unclear.
- Python will verify your selected options against provider results and
  calculate any supported totals. Do not generate totals or arithmetic.

Return structured recommendations. Explain trade-offs and list missing
information clearly. If the retrieved results do not support a reliable
recommendation, use INSUFFICIENT_DATA.
"""


model = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
)


# The LLM recommends options.
# Python validates provider records and performs calculations.
budget_agent = create_agent(
    model=model,
    tools=[],
    system_prompt=SYSTEM_PROMPT,
    response_format=BudgetRecommendationOutput,
)