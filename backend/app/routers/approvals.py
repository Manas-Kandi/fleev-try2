from datetime import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..db import get_session
from ..models.operational import Approval, Activity


router = APIRouter(prefix="/approvals", tags=["approvals"])


@router.get("")
def list_approvals(status: str | None = None):
    with get_session() as s:
        q = s.query(Approval)
        if status:
            q = q.filter(Approval.status == status)
        rows = q.order_by(Approval.created_at.desc()).all()
        return [
            {
                "id": a.id,
                "kind": a.kind,
                "status": a.status,
                "context": a.context,
                "created_at": a.created_at.isoformat(),
                "decided_at": a.decided_at.isoformat() if a.decided_at else None,
            }
            for a in rows
        ]


class ApprovalAction(BaseModel):
    decided_by: str = "supervisor"


@router.post("/{approval_id}/approve")
def approve(approval_id: int, body: ApprovalAction):
    with get_session() as s:
        a = s.get(Approval, approval_id)
        if not a:
            raise HTTPException(404, "Not found")
        if a.status != "pending":
            raise HTTPException(409, "Already decided")
        a.status = "approved"
        a.decided_at = datetime.utcnow()
        a.decided_by = body.decided_by
        s.add(Activity(kind="approval_approved", status="success", message=f"Approval {approval_id} approved", context={"approval_id": approval_id}))
        s.commit()
        return {"ok": True}


@router.post("/{approval_id}/deny")
def deny(approval_id: int, body: ApprovalAction):
    with get_session() as s:
        a = s.get(Approval, approval_id)
        if not a:
            raise HTTPException(404, "Not found")
        if a.status != "pending":
            raise HTTPException(409, "Already decided")
        a.status = "denied"
        a.decided_at = datetime.utcnow()
        a.decided_by = body.decided_by
        s.add(Activity(kind="approval_denied", status="error", message=f"Approval {approval_id} denied", context={"approval_id": approval_id}))
        s.commit()
        return {"ok": True}
