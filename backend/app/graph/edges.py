
from langgraph.graph import END

MAX_REVISIONS = 2


def route_after_planner(state):
    if not state.get("execution_groups"):
        return "judge_node"

    return "dispatch_group_node"


def route_after_group(state):
    groups = state.get("execution_groups", [])
    current_group = state.get("current_group", 0)

    if current_group < len(groups):
        return "dispatch_group_node"

    return "judge_node"


def route_after_judge(state):
    judge = state.get("judge_result", {})

    if judge.get("approved"):
        return END

    if judge.get("needs_user_input"):
        return END

    if not judge.get("agents_to_rerun"):
        return END

    if state.get("revision_count", 0) >= MAX_REVISIONS:
        return END

    return "planner_node"
