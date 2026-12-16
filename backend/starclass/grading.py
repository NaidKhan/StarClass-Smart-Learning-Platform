"""Pure answer normalization and objective grading helpers.

Keeping grading logic in pure functions makes it easy to unit test and guarantees
that seed data, automatic submission grading and manual re-grading agree.
"""

OBJECTIVE_TYPES = ("single_choice", "multiple_choice", "true_false")


def is_objective(question_type):
    return question_type in OBJECTIVE_TYPES


def is_true(value):
    return bool(value)


def normalize_true_false(value):
    """Normalize true/false inputs to 'true' or 'false' (or None when blank)."""
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value).strip().lower()
    if text in ("true", "t", "1", "yes"):
        return "true"
    if text in ("false", "f", "0", "no"):
        return "false"
    return None


def normalize_choice(value):
    """Normalize single/multiple choice answers into a sorted list of unique keys."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        raw_items = list(value)
    else:
        text = str(value).strip()
        if not text:
            return []
        raw_items = text.replace(";", ",").replace("|", ",").split(",")
    keys = []
    for item in raw_items:
        key = str(item).strip().upper()
        if key and key not in keys:
            keys.append(key)
    return sorted(keys)


def normalize_answer(question, raw_answer):
    """Normalize a raw student answer according to the question type."""
    qtype = question.type
    if qtype in ("single_choice", "multiple_choice"):
        keys = normalize_choice(raw_answer)
        if not keys:
            return None
        if qtype == "single_choice":
            return keys[0]
        return ",".join(keys)
    if qtype == "true_false":
        return normalize_true_false(raw_answer)
    if qtype == "short_answer":
        if raw_answer is None:
            return None
        text = str(raw_answer).strip()
        return text[:5000] if text else None
    return None


def correct_keys(question):
    """Return the sorted list of correct option keys for a choice question."""
    return sorted(option.option_key.upper() for option in question.options if option.is_correct)


def correct_answer_text(question):
    """Human readable canonical correct answer for display and reporting."""
    if question.type in ("single_choice", "multiple_choice"):
        return ",".join(correct_keys(question))
    if question.type == "true_false":
        return normalize_true_false(question.correct_answer) or ""
    return (question.correct_answer or "").strip()


def grade_objective(question, raw_answer):
    """Grade an objective question.

    Returns (normalized_answer, is_correct, canonical_correct_answer).
    For short-answer questions is_correct is None because manual grading is needed.
    """
    normalized = normalize_answer(question, raw_answer)
    canonical = correct_answer_text(question)

    if question.type == "single_choice":
        selected = normalize_choice(normalized)
        expected = correct_keys(question)
        return normalized, len(expected) == 1 and selected == expected, canonical

    if question.type == "multiple_choice":
        selected = normalize_choice(normalized)
        expected = correct_keys(question)
        return normalized, bool(expected) and selected == expected, canonical

    if question.type == "true_false":
        return normalized, normalized is not None and normalized == canonical, canonical

    return normalized, None, canonical


def question_public_dict(question, include_answer=False):
    """Serialize a question safely for exam delivery (answers stripped by default)."""
    data = {
        "id": question.id,
        "type": question.type,
        "difficulty": question.difficulty,
        "stem": question.stem,
        "options": [
            {"key": option.option_key, "text": option.option_text}
            for option in sorted(question.options, key=lambda item: item.option_key)
        ],
    }
    if include_answer:
        data["correct_answer"] = correct_answer_text(question)
        data["explanation"] = question.explanation
        data["options"] = [
            {
                "key": option.option_key,
                "text": option.option_text,
                "is_correct": bool(option.is_correct),
            }
            for option in sorted(question.options, key=lambda item: item.option_key)
        ]
    return data
