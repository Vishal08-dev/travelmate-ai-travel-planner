
import asyncio

from app.graph.state import TravelState
from app.graph.helpers import (
    extract_agent_data,
    get_attractions,
    has_material_warnings,
)

from app.agents.planner_agent import plan_trip
from app.agents.transport_agent import transport_agent
from app.agents.accommodation_agent import accommodation_agent
from app.agents.research_agent import research_agent
from app.agents.budget_agent import budget_agent
from app.agents.itinerary_agent import generate_itinerary
from app.agents.judge_agent import review_trip

from app.schemas.budget import BudgetRecommendationOutput
from app.services.budget import (
    validate_recommendations,
    build_budget_analysis,
)


AGENT_FUNCTIONS = {
    "transport": None,
    "accommodation": None,
    "research": None,
    "budget": None,
    "itinerary": None,
}


async def planner_node(state: TravelState):
    """Plan specialist execution or process Judge rerun requests."""

    completed_results = {
        key.removesuffix("_result"): value
        for key, value in state.items()
        if key.endswith("_result") and key != "judge_result"
    }

    result = await plan_trip(
        trip_request=state["trip_request"],
        completed_results=completed_results,
        judge_feedback=state.get("judge_feedback"),
        revision=state.get("revision_count", 0)
    )

    # Honour the Judge's requested reruns.
    judge_result = state.get("judge_result", {})
    requested = judge_result.get("agents_to_rerun", [])

    if not judge_result.get("approved") and requested:
        valid_agents = [
            agent for agent in requested
            if agent in AGENT_FUNCTIONS
        ]

        if valid_agents:
            return {
                "agents_to_run": valid_agents,
                "execution_groups": [valid_agents],
                "planner_reasoning": (
                    "Re-running specialists requested by the Judge."
                ),
                "missing_information": result.get(
                    "missing_information", []
                ),
                "current_group": 0
            }

    return {
        "agents_to_run": result["agents_to_run"],
        "execution_groups": result["execution_groups"],
        "planner_reasoning": result["reasoning"],
        "missing_information": result["missing_information"],
        "current_group": 0
    }


async def transport_node(state: TravelState):
    result = await transport_agent.ainvoke({
        "messages": [{
            "role": "user",
            "content": (
                f"Find transport options for this trip.\n"
                f"Trip request: {state['trip_request']}\n"
                f"Judge feedback: {state.get('judge_feedback')}"
            )
        }]
    })

    return {"transport_result": extract_agent_data(result)}


async def accommodation_node(state: TravelState):
    result = await accommodation_agent.ainvoke({
        "messages": [{
            "role": "user",
            "content": (
                f"Find accommodation for this trip.\n"
                f"Trip request: {state['trip_request']}\n"
                f"Judge feedback: {state.get('judge_feedback')}"
            )
        }]
    })

    return {"accommodation_result": extract_agent_data(result)}


async def research_node(state: TravelState):
    result = await research_agent.ainvoke({
        "messages": [{
            "role": "user",
            "content": (
                f"Research this destination.\n"
                f"Trip request: {state['trip_request']}\n"
                f"Judge feedback: {state.get('judge_feedback')}"
            )
        }]
    })

    return {"research_result": extract_agent_data(result)}


async def budget_node(state: TravelState):
    trip = state["trip_request"]

    expense_context = {
        "transport": state.get("transport_result"),
        "accommodation": state.get("accommodation_result"),
        "research": state.get("research_result"),
        "maximum_budget": trip.get("max_budget"),
        "currency": trip.get("currency", "INR"),
    }

    result = await budget_agent.ainvoke({
        "messages": [{
            "role": "user",
            "content": f"""
Analyse this trip and recommend suitable accommodation
and transport options.

TRIP REQUEST:
{trip}

PROVIDER SEARCH RESULTS:
{expense_context}

Compare options using the user's preferences and budget.
Search results are alternatives, not expenses.
Do not add alternative prices together or invent prices.
Recommendations are not user selections or confirmed bookings.
Return structured recommendations only.
"""
        }]
    })

    structured = result.get("structured_response")

    if isinstance(structured, BudgetRecommendationOutput):
        recommendations = structured.model_dump(mode="json")
    elif isinstance(structured, dict):
        recommendations = structured
    else:
        raise ValueError(
            "Budget Agent did not return structured recommendations."
        )

    recommendations = validate_recommendations(
        recommendations=recommendations,
        accommodation_result=state.get("accommodation_result", {}),
        transport_result=state.get("transport_result", {}),
    )

    analysis = build_budget_analysis(
        recommendations=recommendations,
        maximum_budget=trip.get("max_budget"),
        currency=trip.get("currency", "INR"),
    )

    agent_data = extract_agent_data(result)

    return {
        "budget_result": {
            "status": "SUCCESS",
            "recommendations": recommendations,
            "budget_analysis": analysis,
            "tool_results": agent_data["tool_results"],
        }
    }


async def itinerary_node(state: TravelState):
    trip = state["trip_request"]

    result = await generate_itinerary(
        destination=trip["destination"],
        start_date=str(trip["start_date"]),
        duration_days=trip["duration_days"],
        travellers=trip["travellers"],
        interests=trip.get("interests", []),
        attractions=get_attractions(state.get("research_result", {})),
        accommodation=state.get("accommodation_result"),
        transport=state.get("transport_result"),
        special_requirements=trip.get("special_requirements")
    )

    return {"itinerary_result": result}


async def judge_node(state: TravelState):
    agent_results = {
        key.removesuffix("_result"): value
        for key, value in state.items()
        if key.endswith("_result") and key != "judge_result"
    }

    try:
        result = await review_trip(
            trip_request=state["trip_request"],
            agent_results=agent_results,
            revision=state.get("revision_count", 0)
        )

        approved = bool(result["approved"])
        revision_count = state.get("revision_count", 0)

        if not approved:
            revision_count += 1
            workflow_status = "REVIEW_REQUIRED"
        elif has_material_warnings(agent_results):
            workflow_status = "APPROVED_WITH_WARNINGS"
        else:
            workflow_status = "APPROVED"

        return {
            "judge_result": {
                **result,
                "status": "SUCCESS",
                "workflow_status": workflow_status
            },
            "judge_feedback": result.get("reasoning", ""),
            "workflow_status": workflow_status,
            "revision_count": revision_count
        }

    except Exception as error:
        print(f"Judge Agent unavailable: {error}")

        return {
            "judge_result": {
                "status": "UNAVAILABLE",
                "approved": False,
                "needs_user_input": False,
                "agents_to_rerun": [],
                "issues": ["The Judge could not complete its review."],
                "reasoning": str(error),
                "workflow_status": "JUDGE_UNAVAILABLE"
            },
            "workflow_status": "JUDGE_UNAVAILABLE",
            "judge_feedback": (
                "Judge review could not be completed. "
                "Existing specialist results have been preserved."
            )
        }


def group_complete_node(state: TravelState):
    return {
        "current_group": state.get("current_group", 0) + 1
    }


async def dispatch_group_node(state: TravelState):
    groups = state.get("execution_groups", [])
    current_group = state.get("current_group", 0)

    if current_group >= len(groups):
        return {}

    agents = groups[current_group]

    print(f"\nExecuting group {current_group + 1}: {agents}")

    tasks = []
    task_agents = []
    combined = {}
    errors = list(state.get("errors", []))

    for agent in agents:
        function = AGENT_FUNCTIONS.get(agent)

        if function is None:
            message = f"Unknown agent requested by Planner: {agent}"
            combined[f"{agent}_result"] = {
                "status": "ERROR",
                "error": message
            }
            errors.append(message)
            continue

        tasks.append(function(state))
        task_agents.append(agent)

    results = await asyncio.gather(
        *tasks,
        return_exceptions=True
    )

    for agent, result in zip(task_agents, results):
        if isinstance(result, BaseException):
            message = f"{agent} agent failed: {result}"

            print(message)

            combined[f"{agent}_result"] = {
                "status": "ERROR",
                "error": str(result)
            }
            errors.append(message)
        else:
            combined.update(result)

    combined["errors"] = errors
    return combined


# Register specialist functions after their definitions.
AGENT_FUNCTIONS.update({
    "transport": transport_node,
    "accommodation": accommodation_node,
    "research": research_node,
    "budget": budget_node,
    "itinerary": itinerary_node,
})
