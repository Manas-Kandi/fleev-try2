from fastapi import APIRouter
from ..db import get_session
from ..models.operational import Activity


router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("")
def list_activity(limit: int = 100):
    with get_session() as s:
        rows = s.query(Activity).order_by(Activity.created_at.desc()).limit(limit).all()
        return [
            {
                "id": a.id,
                "kind": a.kind,
                "message": a.message,
                "status": a.status,
                "context": a.context,
                "created_at": a.created_at.isoformat(),
            }
            for a in rows
        ]

