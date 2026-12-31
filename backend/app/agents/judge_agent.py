import os
import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.schemas.judge import JudgeDecision

load_dotenv()

SYSTEM_PROMPT = """
You are TravelMate's Judge Agent.

Your task is to validate specialist results against the original trip
request and the actual provider evidence.

VALIDATION CHECKS

1. Transport:
   - Verify origin, destination and travel dates.
   - Check provider prices, schedules and identifiers.
   - Distinguish one-way and round-trip results.
   - Do not treat route estimates as confirmed transport prices.

2. Accommodation:
   - Verify destination, check-in/check-out dates and traveller details.
   - Check quoted prices and their pricing basis.
   - Distinguish per-night prices from total-stay prices.
   - Do not treat search results as confirmed bookings.

3. Research:
   - Verify destination and weather dates.
   - Check that attractions are supported by retrieved provider data.
   - Missing weather forecasts or unavailable attractions are not
     automatically reasons for another search.

4. Budget:
   - Validate calculations against actual provider evidence.
   - Check that expenses are not double-counted.
   - Check that alternative hotels and transport options are not
     added together.
   - Verify currency consistency.
   - Check whether prices cover the entire journey and all travellers
     before accepting a complete-trip total.
   - Missing prices must remain missing.

5. Itinerary:
   - Verify trip duration and consecutive dates.
   - Check that named attractions exist in supplied research results.
   - Do not approve fabricated attractions.
   - Treat activity timings as proposed schedules, not confirmed
     opening hours or bookings.

IMPORTANT BUDGET VALIDATION RULES

A budget analysis can have status UNKNOWN and still be valid.

UNKNOWN is correct when:
- A required expense has no provider-quoted price.
- A transport price exists but its one-way/round-trip basis is unclear.
- A return journey has not yet been searched.
- The price basis or traveller coverage cannot be verified.
- Required expenses are otherwise incomplete.

Do NOT reject a budget result just because:
- Its total_cost is null.
- Its remaining_budget is null.
- Transport and accommodation search results contain prices.
- Some known quoted expenses are available.

A provider-quoted outbound flight price does not automatically establish
the complete transport cost.

A hotel total and an outbound flight price must not automatically be
combined and presented as the complete trip cost.

Recommendations are not user selections or confirmed bookings.
Known quoted expenses must be distinguished from confirmed expenses.

Do not request a Budget Agent rerun when UNKNOWN is justified by
missing or unclear provider information.

Only flag a budget issue when:
- A calculation is mathematically incorrect.
- Provider evidence contradicts the reported expense.
- An unverified price or expense has been invented.
- A partial budget is incorrectly presented as a complete budget.
- Alternative options have been incorrectly added together.

GENERAL RULES

- Inspect supplied provider evidence, not only agent summaries.
- Never invent missing information.
- Estimates are not confirmed bookings.
- Unknown availability is not confirmed availability.
- Provider unavailability alone is not a reason to request another search.
- Request only necessary specialist reruns.
- Never request the Planner or Judge to run again.
- If essential user information is missing, set needs_user_input to true.
- Do not modify specialist results.

APPROVAL SEMANTICS

The approved field evaluates whether the available plan and specialist
results are valid, consistent, and supported by evidence. It does NOT
mean that every part of the trip is priced, selected, available, or booked.

Approve a valid plan when its limitations are represented honestly.
Do not reject a plan merely because a price, forecast, or provider result
is unavailable. Such limitations can be communicated as warnings by the
workflow status; they do not automatically require specialist reruns.

Reject only when there is a substantive validation issue, such as
fabricated provider data, contradictory dates, invalid calculations,
unsupported itinerary locations, or a partial budget falsely presented
as a complete total.

Return a structured JudgeDecision.
"""

model = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
)

judge_model = model.with_structured_output(JudgeDecision)


def compact_value(value, depth=0):
    """Reduce large provider responses while preserving useful evidence."""

    if depth >= 5:
        return "[Nested data omitted]"

    if isinstance(value, dict):
        return {
            key: compact_value(item, depth + 1)
            for key, item in value.items()
        }

    if isinstance(value, list):
        limit = 8
        compact = [compact_value(item, depth + 1) for item in value[:limit]]

        if len(value) > limit:
            compact.append({
                "_note": f"{len(value) - limit} additional records omitted"
            })

        return compact

    if isinstance(value, str) and len(value) > 500:
        return value[:500] + " [truncated]"

    return value


async def review_trip(
    trip_request: dict,
    agent_results: dict,
    revision: int = 0
):
    compact_results = compact_value(agent_results)

    review_context = {
        "trip_request": trip_request,
        "agent_results": compact_results,
        "revision": revision
    }

    prompt = (
        "Validate these TravelMate results. "
        "Check the provider evidence and return your decision.\n"
        + json.dumps(review_context, separators=(",", ":"), default=str)
    )

    result = await judge_model.ainvoke([
        ("system", SYSTEM_PROMPT),
        ("human", prompt)
    ])

    return result.model_dump(mode="json")
