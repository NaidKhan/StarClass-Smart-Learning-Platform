"""Unified JSON response builders and request parsing helpers."""
from flask import jsonify, request

from .errors import ApiError


def success(data=None, message="OK", status=200):
    """Return the standard success envelope: {code, message, data}."""
    return jsonify({"code": 0, "message": message, "data": data}), status


def get_pagination(default_per_page=12, max_per_page=100):
    """Safely parse ?page= and ?per_page= query parameters."""
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", default_per_page))
    except (TypeError, ValueError):
        raise ApiError("Pagination parameters must be integers.", 400)
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 1
    if per_page > max_per_page:
        per_page = max_per_page
    return page, per_page


def paginated(items, total, page, per_page):
    """Build a consistent paginated payload."""
    pages = (total + per_page - 1) // per_page if per_page else 0
    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
    }


def json_body():
    """Return the parsed JSON body or an empty dict, raising 400 on malformed JSON."""
    data = request.get_json(silent=True)
    if data is None:
        if request.data and request.data.strip():
            raise ApiError("Request body must be valid JSON.", 400)
        return {}
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object.", 400)
    return data
