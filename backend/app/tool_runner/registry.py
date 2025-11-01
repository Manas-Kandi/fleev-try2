from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models.tools import Tool


def list_tools(session: Session) -> list[Tool]:
    return list(session.execute(select(Tool).where(Tool.status == "active")).scalars())


def get_tool_by_name(session: Session, name: str) -> Optional[Tool]:
    return session.execute(select(Tool).where(Tool.name == name, Tool.status == "active")).scalar_one_or_none()

