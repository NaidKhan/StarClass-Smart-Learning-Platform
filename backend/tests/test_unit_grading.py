"""Unit tests for answer normalization and objective grading (pure functions)."""
from types import SimpleNamespace

import pytest

from starclass import grading
from starclass.errors import ApiError
from starclass.utils import parse_datetime


def make_question(qtype, options=None, correct_answer=""):
    opts = [SimpleNamespace(option_key=key, is_correct=is_correct) for key, is_correct in (options or [])]
    return SimpleNamespace(type=qtype, options=opts, correct_answer=correct_answer)


# ---- utils unit tests -------------------------------------------------
def test_parse_datetime_accepts_z_suffix_and_converts_to_naive_utc():
    dt = parse_datetime("2026-12-23T10:00:00Z")
    assert dt.tzinfo is None
    assert (dt.year, dt.month, dt.day, dt.hour) == (2026, 12, 23, 10)


def test_parse_datetime_converts_offset_to_utc():
    dt = parse_datetime("2026-12-23T18:00:00+08:00")
    assert dt.hour == 10 and dt.minute == 0


def test_parse_datetime_rejects_invalid_value():
    with pytest.raises(ApiError) as exc:
        parse_datetime("not-a-date", "start_at")
    assert exc.value.status == 400


def test_normalize_true_false_handles_variants_and_invalid_values():
    assert grading.normalize_true_false(True) == "true"
    assert grading.normalize_true_false("YES") == "true"
    assert grading.normalize_true_false("0") == "false"
    assert grading.normalize_true_false("maybe") is None
    assert grading.normalize_true_false(None) is None


def test_normalize_choice_handles_lists_duplicates_and_case():
    assert grading.normalize_choice(["c", "A", "a"]) == ["A", "C"]
    assert grading.normalize_choice("B,A,B") == ["A", "B"]
    assert grading.normalize_choice("") == []
    assert grading.normalize_choice(None) == []


def test_grade_single_choice_correct_and_incorrect():
    question = make_question("single_choice", [("A", False), ("B", True), ("C", False)])
    normalized, is_correct, canonical = grading.grade_objective(question, "b")
    assert normalized == "B"
    assert is_correct is True
    assert canonical == "B"
    _, wrong_correct, _ = grading.grade_objective(question, "A")
    assert wrong_correct is False


def test_grade_multiple_choice_is_all_or_nothing():
    question = make_question("multiple_choice", [("A", True), ("B", True), ("C", True), ("D", False)])
    assert grading.grade_objective(question, ["A", "B", "C"])[1] is True
    assert grading.grade_objective(question, "C,A,B")[1] is True
    assert grading.grade_objective(question, ["A", "B"])[1] is False
    assert grading.grade_objective(question, ["A", "B", "C", "D"])[1] is False


def test_grade_true_false():
    question = make_question("true_false", correct_answer="false")
    assert grading.grade_objective(question, "False")[1] is True
    assert grading.grade_objective(question, "true")[1] is False
    assert grading.grade_objective(question, None)[1] is False


def test_short_answer_is_not_auto_graded():
    question = make_question("short_answer", correct_answer="Reference answer")
    normalized, is_correct, canonical = grading.grade_objective(question, "  My answer  ")
    assert normalized == "My answer"
    assert is_correct is None
    assert canonical == "Reference answer"
    assert grading.grade_objective(question, "   ")[0] is None


def test_question_public_dict_strips_answers():
    question = make_question("single_choice", [("A", True), ("B", False)], correct_answer="A")
    question.id = 1
    question.difficulty = "easy"
    question.stem = "Sample?"
    question.explanation = "Because."
    opts = question.options
    for option, (key, text) in zip(opts, [("A", "First"), ("B", "Second")]):
        option.option_key, option.option_text = key, text
    public = grading.question_public_dict(question, include_answer=False)
    assert "correct_answer" not in public
    assert all("is_correct" not in option for option in public["options"])
    with_answer = grading.question_public_dict(question, include_answer=True)
    assert with_answer["correct_answer"] == "A"
    assert with_answer["options"][0]["is_correct"] is True
