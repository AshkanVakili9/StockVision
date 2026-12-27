import pytest

from stockvision_ai.line_counter import LineCounter


def run(counter, xs, y=0.5, track_id=1):
    return [event for x in xs for _, event in counter.update({track_id: (x, y)})]


@pytest.fixture
def counter():
    return LineCounter((0.5, 0.0), (0.5, 1.0))  # top to bottom, middle of the frame


def test_direction(counter):
    assert run(counter, [0.8, 0.6, 0.4, 0.2]) == ["INBOUND"]
    assert run(counter, [0.4, 0.6]) == ["OUTBOUND"]


def test_reverse_swaps_direction():
    assert run(LineCounter((0.5, 0), (0.5, 1), reverse=True), [0.8, 0.2]) == ["OUTBOUND"]


def test_shaking_on_the_line_is_not_counted(counter):
    assert run(counter, [0.8, 0.51, 0.49, 0.51, 0.49, 0.51, 0.8]) == []


def test_slow_crossing_is_counted_once(counter):
    assert run(counter, [0.8, 0.51, 0.5, 0.49, 0.3]) == ["INBOUND"]


def test_passing_beyond_the_end_of_the_line_is_ignored():
    assert run(LineCounter((0.5, 0.0), (0.5, 0.4)), [0.8, 0.2], y=0.9) == []


def test_objects_are_independent(counter):
    counter.update({1: (0.8, 0.3), 2: (0.2, 0.6)})
    assert counter.update({1: (0.2, 0.3), 2: (0.8, 0.6)}) == [(1, "INBOUND"), (2, "OUTBOUND")]


def test_zero_length_line_is_rejected():
    with pytest.raises(ValueError):
        LineCounter((0.5, 0.5), (0.5, 0.5))
