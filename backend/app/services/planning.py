import json
from typing import Any, Dict, List
from ..models.tools import Tool
from ..services.llm import llm


PLANNER_SYSTEM = (
    "You are a planning system for an autonomous business agent. "
    "Given a goal and available tools (with names and descriptions), output a strict JSON plan "
    "with fields: steps (array of {tool, inputs, rationale}), success_criteria (array of strings). "
    "Only use provided tool names. If missing tools are required, add a step with tool 'CREATE_TOOL' and a 'spec' field. "
    "Respond with JSON only."
)


def build_plan(goal: str, tools: List[Tool]) -> Dict[str, Any]:
    tool_summaries = [
        {"name": t.name, "version": t.version, "description": t.description or ""}
        for t in tools
    ]
    user = {
        "goal": goal,
        "tools": tool_summaries,
        "format": {
            "type": "object",
            "properties": {
                "steps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "tool": {"type": "string"},
                            "inputs": {"type": "object"},
                            "rationale": {"type": "string"},
                        },
                        "required": ["tool", "inputs"],
                    },
                },
                "success_criteria": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["steps", "success_criteria"],
        },
    }
    content = llm.chat(
        [
            {"role": "system", "content": PLANNER_SYSTEM},
            {"role": "user", "content": json.dumps(user)},
        ]
    )
    try:
        plan = json.loads(content)
    except json.JSONDecodeError:
        plan = {"steps": [], "success_criteria": ["Planner returned invalid JSON."]}

    # Fallback for common inventory optimization goal
    if not plan.get("steps"):
        lower = goal.lower()
        if "inventory" in lower or "stock" in lower:
            plan = {
                "steps": [
                    {"tool": "fetch_inventory_levels", "inputs": {}, "rationale": "Get current inventory"},
                    {"tool": "calculate_optimal_reorder_quantity", "inputs": {}, "rationale": "Compute EOQ suggestions"},
                    {"tool": "reorder_low_stock_items", "inputs": {}, "rationale": "Create purchase orders for low-stock items"},
                ],
                "success_criteria": ["All low-stock books have pending purchase orders"],
            }
    return plan
