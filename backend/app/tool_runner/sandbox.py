import importlib
import json
import multiprocessing as mp
import traceback
from datetime import datetime
from typing import Any, Dict

from sqlalchemy.orm import Session
from ..models.tools import Tool, ToolExecution
from ..models.operational import Activity, Approval
from ..config import settings


def _run_tool(module_name: str, func_name: str, inputs: Dict[str, Any], queue: mp.Queue):
    try:
        module = importlib.import_module(module_name)
        func = getattr(module, func_name)
        result = func(**inputs)
        queue.put({"ok": True, "result": result})
    except Exception as e:  # noqa: BLE001
        queue.put({"ok": False, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()})


def maybe_require_approval(session: Session, tool: Tool, inputs: Dict[str, Any]) -> tuple[bool, dict]:
    # Policy: reorder_low_stock_items always requires approval unless already approved
    if tool.name == "reorder_low_stock_items":
        # Check existing approval status
        existing = (
            session.query(Approval)
            .filter(Approval.kind == f"tool:{tool.name}")
            .order_by(Approval.created_at.desc())
            .first()
        )
        if existing:
            if existing.status == "approved":
                return False, {"via": "prior_approval"}
            if existing.status == "pending":
                return True, {"reason": "awaiting_existing_approval", "approval_id": existing.id}
            if existing.status == "denied":
                return True, {"reason": "denied_previously"}
        return True, {"reason": "policy_reorder_always_review"}
    return False, {}


def execute_tool(session: Session, tool: Tool, inputs: Dict[str, Any], goal_id: int | None, workflow_id: int | None, timeout: int = 30) -> dict:
    entry = ToolExecution(
        tool_id=tool.id,
        tool_version=tool.version,
        goal_id=goal_id,
        workflow_id=workflow_id,
        inputs=inputs,
        status="started",
    )
    session.add(entry)
    session.flush()

    need_approval, context = maybe_require_approval(session, tool, inputs)
    if need_approval:
        # Create an approval only if not already pending
        existing = (
            session.query(Approval)
            .filter(Approval.kind == f"tool:{tool.name}", Approval.status == "pending")
            .order_by(Approval.created_at.desc())
            .first()
        )
        if not existing:
            approval = Approval(kind=f"tool:{tool.name}", status="pending", context={"tool": tool.name, "inputs": inputs, **context})
            session.add(approval)
            session.flush()
            session.add(Activity(kind="approval_required", status="needs_attention", message=f"Approval required for {tool.name}", context={"approval_id": approval.id, "tool": tool.name}))
        entry.status = "blocked"
        session.commit()
        return {"status": "blocked", "approval_required": True}

    # run in a subprocess for basic isolation
    module_name, func_name = tool.entrypoint.split(":")
    queue: mp.Queue = mp.Queue()
    proc = mp.Process(target=_run_tool, args=(module_name, func_name, inputs, queue))
    proc.start()
    proc.join(timeout)

    if proc.is_alive():
        proc.terminate()
        entry.status = "timeout"
        session.add(Activity(kind="tool_timeout", status="error", message=f"Tool {tool.name} timed out", context={"inputs": inputs}))
        session.commit()
        return {"status": "timeout"}

    payload = queue.get() if not queue.empty() else {"ok": False, "error": "no output"}
    if payload.get("ok"):
        entry.status = "succeeded"
        entry.outputs = payload.get("result")
        entry.finished_at = datetime.utcnow()
        session.add(Activity(kind="tool_succeeded", status="success", message=f"{tool.name} executed", context={"outputs": entry.outputs}))
        session.commit()
        return {"status": "succeeded", "outputs": entry.outputs}
    else:
        entry.status = "failed"
        entry.error = payload.get("error")
        entry.finished_at = datetime.utcnow()
        session.add(Activity(kind="tool_failed", status="error", message=f"{tool.name} failed: {entry.error}", context={"trace": payload.get("trace")}))
        session.commit()
        return {"status": "failed", "error": entry.error}
