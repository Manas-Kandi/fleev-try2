from fastapi import APIRouter
from ..db import get_session
from ..models.tools import Tool


router = APIRouter(prefix="/tools", tags=["tools"])


@router.get("")
def list_tools_api():
    with get_session() as s:
        rows = s.query(Tool).order_by(Tool.name.asc(), Tool.version.desc()).all()
        return [
            {
                "id": t.id,
                "name": t.name,
                "version": t.version,
                "description": t.description,
                "entrypoint": t.entrypoint,
                "status": t.status,
            }
            for t in rows
        ]

