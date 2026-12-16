"""Shared repository helpers (data-access layer)."""
from ..extensions import db


def paginate_statement(statement, page, per_page):
    """Execute a SELECT statement with LIMIT/OFFSET and return (rows, total)."""
    count_statement = db.select(db.func.count()).select_from(statement.order_by(None).subquery())
    total = db.session.scalar(count_statement) or 0
    rows = db.session.execute(
        statement.offset((page - 1) * per_page).limit(per_page)
    ).scalars().all()
    return list(rows), int(total)
