import pytest

from app.grades import average, gpa, is_pass, letter_grade


@pytest.mark.parametrize("marks, expected", [
    (100, "A"), (85, "A"), (84.9, "B"), (70, "B"),
    (60, "C"), (50, "D"), (49, "F"), (0, "F"),
])
def test_letter_grade_boundaries(marks, expected):
    assert letter_grade(marks) == expected


@pytest.mark.parametrize("bad", [-1, 101])
def test_letter_grade_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        letter_grade(bad)


def test_average():
    assert average([80, 90, 70]) == 80.0


def test_average_empty_list():
    with pytest.raises(ValueError):
        average([])


def test_gpa_weighted_by_credit_hours():
    # A (4.0) x 3 credits + C (2.0) x 1 credit = 14 / 4 = 3.5
    assert gpa([(90, 3), (65, 1)]) == 3.5


def test_gpa_zero_credits():
    with pytest.raises(ValueError):
        gpa([])



@pytest.mark.parametrize("marks, expected", [
    (100, True), (50, True), (49.9, False), (0, False),
])
def test_is_pass_boundaries(marks, expected):
    assert is_pass(marks) is expected


def test_is_pass_just_above_boundary():
    assert is_pass(50.1) is True


@pytest.mark.parametrize("bad", [-1, -0.1, 100.1, 101])
def test_is_pass_rejects_invalid_marks(bad):
    with pytest.raises(ValueError):
        is_pass(bad)


def test_gpa_with_b_grade():
    # B (3.0) x 2 credits = 6 / 2 = 3.0
    assert gpa([(75, 2)]) == 3.0

