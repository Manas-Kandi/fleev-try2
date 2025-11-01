from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..db import get_session
from ..models.operational import Goal, Workflow, Activity
from ..tool_runner.registry import list_tools, get_tool_by_name
from ..services.planning import build_plan
from ..tool_runner.sandbox import execute_tool


router = APIRouter(prefix="/goals", tags=["goals"])


class GoalCreate(BaseModel):
    title: str
    description: str | None = None
    priority: int = 3


@router.post("")
def create_goal(payload: GoalCreate):
    with get_session() as s:
        goal = Goal(title=payload.title, description=payload.description, priority=payload.priority, status="pending")
        s.add(goal)
        s.flush()
        s.add(Activity(kind="goal_created", status="success", message=f"Goal created: {goal.title}", context={"goal_id": goal.id}))
        s.commit()
        return {"id": goal.id, "status": goal.status}


@router.get("")
def list_goals():
    with get_session() as s:
        rows = s.query(Goal).order_by(Goal.created_at.desc()).all()
        return [
            {"id": g.id, "title": g.title, "status": g.status, "priority": g.priority, "updated_at": g.updated_at.isoformat()}
            for g in rows
        ]


@router.post("/{goal_id}/plan")
def plan_goal(goal_id: int):
    with get_session() as s:
        goal = s.get(Goal, goal_id)
        if not goal:
            raise HTTPException(404, "Goal not found")
        tools = list_tools(s)
        plan = build_plan(goal.title, tools)
        wf = Workflow(goal_id=goal.id, plan=plan, status="planned")
        s.add(wf)
        s.add(Activity(kind="plan_created", status="success", message=f"Plan created for goal {goal.id}", context={"workflow_id": None}))
        goal.status = "planned"
        s.commit()
        return {"workflow_id": wf.id, "plan": plan}


@router.post("/{goal_id}/run")
def run_goal(goal_id: int):
    with get_session() as s:
        wf = s.query(Workflow).filter(Workflow.goal_id == goal_id).order_by(Workflow.created_at.desc()).first()
        goal = s.get(Goal, goal_id)
        if not wf or not goal:
            raise HTTPException(404, "Goal or plan not found")
        steps = (wf.plan or {}).get("steps", [])
        results = []
        for idx, step in enumerate(steps):
            tool_name = step.get("tool")
            inputs = step.get("inputs", {})
            if tool_name == "CREATE_TOOL":
                # For MVP: log and skip creation
                s.add(Activity(kind="tool_creation_requested", status="info", message="Tool creation requested", context={"spec": inputs}))
                s.commit()
                results.append({"step": idx, "status": "skipped_create_tool"})
                continue
            t = get_tool_by_name(s, tool_name)
            if not t:
                s.add(Activity(kind="tool_missing", status="error", message=f"Missing tool {tool_name}", context={}))
                s.commit()
                results.append({"step": idx, "status": "missing_tool", "tool": tool_name})
                continue
            out = execute_tool(s, t, inputs, goal_id=goal_id, workflow_id=wf.id)
            results.append({"step": idx, "tool": tool_name, **out})
            if out.get("status") in {"failed", "timeout", "blocked"}:
                wf.status = out["status"]
                goal.status = "needs_attention" if out.get("approval_required") else "blocked"
                s.commit()
                return {"status": wf.status, "results": results}

        wf.status = "completed"
        goal.status = "completed"
        s.add(Activity(kind="goal_completed", status="success", message=f"Goal {goal_id} completed", context={}))
        s.commit()
        return {"status": "completed", "results": results}
