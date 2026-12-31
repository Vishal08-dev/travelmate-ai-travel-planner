
from typing import TypedDict


class TravelState(TypedDict, total=False):

    # Original user request
    trip_request: dict

    # Planner decisions
    agents_to_run: list[str]
    execution_groups: list[list[str]]
    planner_reasoning: str
    missing_information: list[str]

    # Specialist agent results
    transport_result: dict
    accommodation_result: dict
    research_result: dict
    budget_result: dict
    itinerary_result: dict

    # User-confirmed selections
    selected_transport: dict
    selected_accommodation: dict

    # Judge results
    judge_result: dict
    judge_feedback: str

    # Workflow control
    revision_count: int
    current_group: int
    workflow_status: str

    # Final response
    final_result: dict

    # Error tracking
    errors: list[str]
