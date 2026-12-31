from langgraph.graph import StateGraph, START
from langgraph.checkpoint.memory import InMemorySaver

from app.graph.state import TravelState

from app.graph.nodes import (
    planner_node,
    dispatch_group_node,
    group_complete_node,
    judge_node,
    transport_node,
    accommodation_node,
    research_node,
    budget_node,
    itinerary_node
)

from app.graph.edges import (
    route_after_planner,
    route_after_group,
    route_after_judge
)


def build_workflow():

    builder = StateGraph(TravelState)

    # Register nodes
    builder.add_node("planner_node", planner_node)
    builder.add_node("dispatch_group_node", dispatch_group_node)

    builder.add_node("transport_node", transport_node)
    builder.add_node("accommodation_node", accommodation_node)
    builder.add_node("research_node", research_node)
    builder.add_node("budget_node", budget_node)
    builder.add_node("itinerary_node", itinerary_node)

    builder.add_node("group_complete_node", group_complete_node)
    builder.add_node("judge_node", judge_node)

    # Starting point
    builder.add_edge(START, "planner_node")

    # Planner decides what happens next
    builder.add_conditional_edges(
        "planner_node",
        route_after_planner
    )

    # Dispatch agents concurrently
    builder.add_edge(
        "dispatch_group_node",
        "group_complete_node"
    )

    # Move to the next execution group
    builder.add_conditional_edges(
        "group_complete_node",
        route_after_group
    )

    # Judge reviews the results
    builder.add_conditional_edges(
        "judge_node",
        route_after_judge
    )

    # Checkpoint memory
    checkpointer = InMemorySaver()

    graph = builder.compile(
        checkpointer=checkpointer
    )

    return graph


travel_graph = build_workflow()