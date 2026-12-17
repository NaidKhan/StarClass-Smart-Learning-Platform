"""Small helpers shared by service modules."""
from ..models import AuditLog
from ..repositories import AdminRepository


def record_audit(user, action, entity_type="system", entity_id=None, detail=""):
    """Stage an audit log entry in the current session (committed by caller)."""
    AdminRepository.add_log(
        AuditLog(
            user_id=user.id if user else None,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            detail=(detail or "")[:500],
        )
    )
