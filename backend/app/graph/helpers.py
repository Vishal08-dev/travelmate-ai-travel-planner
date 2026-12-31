
import json


def parse_tool_content(content):
    """Convert tool output into Python data when possible."""

    if isinstance(content, list):
        content = "\n".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict)
        )

    if isinstance(content, str):
        try:
            return json.loads(content)
        except (json.JSONDecodeError, TypeError):
            return content

    return content


def calculate_agent_status(tool_results):
    """Determine agent status from the actual tool results."""

    if not tool_results:
        return "SUCCESS"

    statuses = [
        str(item["data"].get("status", "")).upper()
        for item in tool_results
        if isinstance(item.get("data"), dict)
    ]

    if not statuses:
        return "SUCCESS"

    successful = "SUCCESS" in statuses
    unsuccessful = any(
        status in {"ERROR", "UNAVAILABLE", "NO_RESULTS", "PARTIAL"}
        for status in statuses
    )

    if successful and unsuccessful:
        return "PARTIAL"

    if successful:
        return "SUCCESS"

    if "ERROR" in statuses:
        return "ERROR"

    if "UNAVAILABLE" in statuses:
        return "UNAVAILABLE"

    if "NO_RESULTS" in statuses:
        return "NO_RESULTS"

    return "SUCCESS"


def extract_agent_data(result):
    """Extract tool outputs and the agent's final response."""

    tool_results = []
    final_response = None

    for message in result.get("messages", []):
        if message.type == "tool":
            tool_results.append({
                "tool": getattr(message, "name", None),
                "data": parse_tool_content(message.content)
            })

        elif message.type == "ai" and message.content:
            final_response = message.content

    return {
        "status": calculate_agent_status(tool_results),
        "tool_results": tool_results,
        "summary": final_response
    }


def get_attractions(research_result):
    """Extract verified attraction records from research results."""

    if not isinstance(research_result, dict):
        return []

    for item in research_result.get("tool_results", []):
        if item.get("tool") == "find_nearby_attractions":
            data = item.get("data", {})

            if isinstance(data, dict):
                return data.get("attractions", [])

    return []


def has_material_warnings(agent_results):
    """Check for incomplete or unavailable specialist information."""

    warning_statuses = {
        "PARTIAL",
        "NO_RESULTS",
        "UNAVAILABLE",
        "ERROR"
    }

    for result in agent_results.values():
        if not isinstance(result, dict):
            continue

        if result.get("missing_information") or result.get("warnings"):
            return True

        if str(result.get("status", "")).upper() in warning_statuses:
            return True

        budget = result.get("budget_analysis", {})

        if isinstance(budget, dict):
            if str(budget.get("status", "")).upper() in {
                "UNKNOWN", "PARTIAL"
            }:
                return True

            if budget.get("missing_information") or budget.get("warnings"):
                return True

        for tool in result.get("tool_results", []):
            data = tool.get("data", {})

            if isinstance(data, dict):
                if str(data.get("status", "")).upper() in warning_statuses:
                    return True

    return False
