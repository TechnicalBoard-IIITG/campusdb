"""Checks of the exercise system itself. These run without a database."""

import pytest

from app import exercises
from app.config import ROOT
from app.database import ExerciseIncomplete, sql_is_incomplete, todo


def test_ids_are_e00_to_e16():
    assert [e.id for e in exercises.EXERCISES] == [f"E{i:02d}" for i in range(17)]


@pytest.mark.parametrize("exercise", exercises.EXERCISES, ids=lambda e: e.id)
def test_every_exercise_is_complete(exercise):
    for name in (
        "title",
        "objective",
        "concept",
        "file",
        "function",
        "expected",
        "unlocks",
        "verify_command",
        "docs",
    ):
        assert getattr(exercise, name), f"{exercise.id} has no {name}"
    assert len(exercise.hints) >= 2
    assert exercise.check is not None
    assert exercise.verify_command.endswith(exercise.id)
    assert (ROOT / exercise.docs).exists(), f"missing {exercise.docs}"


def test_todo_raises():
    with pytest.raises(ExerciseIncomplete) as info:
        todo("E05")
    assert info.value.exercise_id == "E05"


@pytest.mark.parametrize(
    ("sql", "incomplete"),
    [
        ("SELECT 1", False),
        ("-- TODO E03: write it", True),
        ("SELECT *\nFROM projects -- TODO E07", True),
        ("-- just a comment\n   \n", True),
        ("", True),
        ("SELECT 'todo' AS lower_case_is_fine", False),
    ],
)
def test_sql_is_incomplete(sql, incomplete):
    assert sql_is_incomplete(sql) is incomplete


def test_find_is_case_insensitive():
    assert exercises.find("e05").id == "E05"
    assert exercises.find("E99") is None


def make(check):
    return exercises.Exercise(
        "E05", "t", "o", "c", "f", "fn", "e", "u", ["a", "b"], "cmd E05", "d", check=check
    )


def test_verify_maps_states():
    def incomplete():
        raise ExerciseIncomplete("E05")

    def blocked():
        raise ExerciseIncomplete("E04")

    def wrong():
        raise exercises.VerifyFailed("not right")

    def crash():
        raise RuntimeError("boom")

    assert exercises.verify(make(lambda: "fine"))["status"] == "done"
    assert exercises.verify(make(incomplete))["status"] == "pending"
    result = exercises.verify(make(blocked))
    assert result["status"] == "blocked" and "E04" in result["message"]
    assert exercises.verify(make(wrong)) == {
        "id": "E05",
        "status": "failed",
        "message": "not right",
    }
    assert exercises.verify(make(crash))["status"] == "failed"
