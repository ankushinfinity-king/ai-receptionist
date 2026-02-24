"""Business logic functions for the voice agent."""

import json
from typing import Any

import structlog

logger = structlog.get_logger()


def classify_lead(intent: str) -> str:
    """
    Classify a customer intent into a business lead category.

    Args:
        intent: Raw customer intent description.

    Returns:
        Lead classification as one of: "hot", "warm", "cold".
    """
    intent_lower = intent.lower()
    hot_keywords = ["buy", "purchase", "demo", "trial", "now", "urgent", "asap", "immediately"]
    warm_keywords = ["interested", "considering", "quote", "pricing", "compare", "learn"]

    if any(kw in intent_lower for kw in hot_keywords):
        return "hot"
    if any(kw in intent_lower for kw in warm_keywords):
        return "warm"
    return "cold"


def estimate_revenue(intent: str, urgency: str) -> int:
    """
    Estimate potential revenue based on customer intent and urgency.

    Args:
        intent: Customer intent description.
        urgency: Urgency level (high, medium, low).

    Returns:
        Estimated revenue in USD.
    """
    base_values = {
        "high": 50000,
        "medium": 25000,
        "low": 10000,
    }

    urgency_lower = urgency.lower()
    base = base_values.get(urgency_lower, 10000)

    enterprise_keywords = ["enterprise", "organization", "company", "team", "department"]
    if any(kw in intent.lower() for kw in enterprise_keywords):
        base *= 2

    return base


def schedule_followup(urgency: str) -> str:
    """
    Determine appropriate follow-up timing based on urgency.

    Args:
        urgency: Urgency level (high, medium, low).

    Returns:
        Recommended follow-up timeframe.
    """
    schedule_map = {
        "high": "within 2 hours",
        "medium": "within 24 hours",
        "low": "within 3 business days",
    }

    return schedule_map.get(urgency.lower(), "within 1 week")


def tools() -> list[dict[str, Any]]:
    """
    Return function schemas for Mistral tool calling.

    Returns:
        List of function schemas compatible with Mistral API.
    """
    return [
        {
            "type": "function",
            "function": {
                "name": "classify_lead",
                "description": "Classify a customer intent into a business lead category",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "intent": {
                            "type": "string",
                            "description": "Raw customer intent description",
                        },
                    },
                    "required": ["intent"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "estimate_revenue",
                "description": "Estimate potential revenue based on customer intent and urgency",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "intent": {
                            "type": "string",
                            "description": "Customer intent description",
                        },
                        "urgency": {
                            "type": "string",
                            "description": "Urgency level (high, medium, low)",
                        },
                    },
                    "required": ["intent", "urgency"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "schedule_followup",
                "description": "Determine appropriate follow-up timing based on urgency",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "urgency": {
                            "type": "string",
                            "description": "Urgency level (high, medium, low)",
                        },
                    },
                    "required": ["urgency"],
                },
            },
        },
    ]


def dispatch_tool(name: str, arguments: dict[str, Any]) -> str:
    """
    Execute a tool by name with provided arguments.

    Args:
        name: Tool name to execute.
        arguments: Dictionary of arguments for the tool.

    Returns:
        JSON string result of tool execution.
    """
    result: Any

    if name == "classify_lead":
        result = classify_lead(arguments["intent"])
    elif name == "estimate_revenue":
        result = estimate_revenue(arguments["intent"], arguments["urgency"])
    elif name == "schedule_followup":
        result = schedule_followup(arguments["urgency"])
    else:
        raise ValueError(f"Unknown tool: {name}")

    logger.info("tool_executed", tool=name, result=result)
    return json.dumps({"result": result})
