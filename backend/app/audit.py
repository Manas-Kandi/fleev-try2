from sqlalchemy.orm import Session
from .models.operational import AuditLog


def log_audit(session: Session, actor: str, action: str, details: dict | None = None):
    entry = AuditLog(actor=actor, action=action, details=details or {})
    session.add(entry)

