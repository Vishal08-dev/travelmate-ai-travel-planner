
import os
import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.schemas.planner import PlannerDecision

load_dotenv()

SYSTEM_PROMPT = """
You are TravelMate's Planner Agent.

Choose which specialist agents are needed and arrange them into
execution groups. Agents in the same group run in parallel.

Available agents:
- transport: routes, flights, trains and buses
- accommodation: hotels and other properties
- research: weather and destination attractions
- budget: expense calculations using retrieved prices
- itinerary: day-wise travel plan

Rules:
1. Select agents according to the trip request.

2. Do not select agents whose tasks are already completed successfully.

3. Transport, accommodation and research can usually run in parallel.

4. Budget must run after the required expense information is available.

5. Itinerary must run after relevant research and travel information.

6. Use later groups for tasks that depend on earlier results.

7. When Judge feedback is provided:
   - Read the identified issues carefully.
   - Re-run only the specialists needed to fix those issues.
   - Consider the Judge's requested agents_to_rerun.
   - Do not repeat successful specialist tasks unnecessarily.
   - Preserve valid existing results.

8. If a provider returned NO_RESULTS or UNAVAILABLE,
   do not repeatedly search it unless the Judge identifies
   a correctable issue.
9. Never schedule the Planner or Judge.
10. Never invent results or execute specialist tasks yourself.
11. Return empty groups if no specialist is needed.
12. Every selected agent must appear in exactly one execution group.

Return a valid PlannerDecision.
"""

model = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
)

planner_model = model.with_structured_output(PlannerDecision)


def compact_completed_results(completed_results: dict) -> dict:
    """Send completion metadata instead of large provider responses."""

    compact = {}

    for agent_name, result in completed_results.items():

        if not isinstance(result, dict):
            compact[agent_name] = {"status": "UNKNOWN"}
            continue

        status = result.get("status")

        if status is None:
            if result.get("error"):
                status = "ERROR"
            elif result.get("tool_results"):
                status = "COMPLETED"
            else:
                status = "UNKNOWN"

        compact[agent_name] = {
            "status": status,
            "error": result.get("error")
        }

    return compact


async def plan_trip(
    trip_request: dict,
    completed_results: dict | None = None,
    judge_feedback: str | None = None,
    revision: int = 0
):
    planning_context = {
        "trip_request": trip_request,
        "completed_results": compact_completed_results(
            completed_results or {}
        ),
        "judge_feedback": judge_feedback,
        "revision": revision
    }

    prompt = (
        "Plan the specialist execution for this trip. "
        "Return only the structured planning decision.\n"
        + json.dumps(
            planning_context,
            separators=(",", ":"),
            default=str
        )
    )

    result = await planner_model.ainvoke([
        ("system", SYSTEM_PROMPT),
        ("human", prompt)
    ])

    return result.model_dump(mode="json")
