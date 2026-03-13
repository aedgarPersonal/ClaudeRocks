# =============================================================================
# Audit Service
# =============================================================================
#
# DECISION: Application-Level Audit Logging
# Every data mutation (create, update, delete) is recorded in the audit_logs
# table. This provides a complete, queryable history of all changes.
#
# WHY APPLICATION-LEVEL (not database triggers):
# 1. Captures WHO made the change (user context from the request)
# 2. Captures WHY (we can add reason/context metadata)
# 3. Portable across databases (triggers are vendor-specific SQL)
# 4. Testable in unit tests without a database
# 5. Can include business-level context (not just raw column changes)
#
# TRADE-OFFS:
# - Developers must remember to call audit functions (triggers are automatic)
# - Bulk operations need special handling
# - If the app bypasses the service layer, changes go unaudited
#
# BEST PRACTICE: In production, consider making audit_logs append-only at the
# database level (revoke UPDATE/DELETE permissions on the audit table).
# =============================================================================

import json
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditLog


async def log_audit(
    db: AsyncSession,
    user_id: int,
    entity_type: str,
    entity_id: int | None,
    action: str,
    old_value: dict | None = None,
    new_value: dict | None = None,
    metadata: dict | None = None,
):
    """
    Record an audit log entry.

    Parameters:
    - user_id: Who performed the action
    - entity_type: What kind of thing was affected ("big_rock", "user")
    - entity_id: The specific entity's ID (None for new entities before save)
    - action: What happened ("create", "update", "delete")
    - old_value: State before the change (None for creates)
    - new_value: State after the change (None for deletes)
    - metadata: Additional context (IP address, user agent, etc.)

    DECISION: Serialization Format — JSON Strings
    We serialize old_value and new_value as JSON strings in TEXT columns.

    ALTERNATIVES:
    - JSON column type: SQLite doesn't support native JSON columns well.
      PostgreSQL has excellent JSONB support with indexing and querying.
    - Pickle: Python-specific binary format. Not human-readable, security
      risk (arbitrary code execution on deserialization).
    - MessagePack: Compact binary format. Faster than JSON but not
      human-readable.

    JSON strings are universally readable and work with any database.
    """
    audit_entry = AuditLog(
        user_id=user_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        old_value=json.dumps(old_value) if old_value else None,
        new_value=json.dumps(new_value) if new_value else None,
        metadata_=json.dumps(metadata) if metadata else None,
        timestamp=datetime.utcnow(),
    )
    db.add(audit_entry)
    # Note: We don't commit here — the caller's transaction will commit.
    # This ensures the audit log and the actual change are atomic.
    # If the main operation fails and rolls back, the audit entry is also
    # rolled back. No orphaned audit records.


def rock_to_dict(rock) -> dict:
    """
    Convert a BigRock model instance to a dictionary for audit logging.

    DECISION: Manual serialization vs automatic
    We explicitly list fields rather than using __dict__ or vars() because:
    1. __dict__ includes SQLAlchemy internal state (_sa_instance_state)
    2. We control exactly what gets logged (no accidental data leaks)
    3. Dates need explicit string conversion for JSON serialization
    """
    return {
        "id": rock.id,
        "title": rock.title,
        "description": rock.description,
        "rock_date": str(rock.rock_date),
        "visibility": rock.visibility.value if rock.visibility else None,
        "rock_number": rock.rock_number,
    }
