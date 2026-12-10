import numpy as np
import pytest

import tidypipe
from tidypipe import Pipeline, Step, pipe, tap


def test_version_exposed() -> None:
    assert tidypipe.__version__


@pytest.mark.parametrize(
    ("value", "step", "expected"),
    [
        (5, pipe(lambda x: x + 1), 6),
        ([3, 1, 2], pipe(sorted), [1, 2, 3]),
        ("a,b", pipe(str.split, ","), ["a", "b"]),
        (2, pipe(pow, 3), 8),
        ({"k": 1}, pipe(dict.get, "k"), 1),
    ],
)
def test_pipe_generic_objects(value: object, step: Step, expected: object) -> None:
    assert (value >> step) == expected


def test_pipe_with_numpy_does_not_broadcast() -> None:
    arr = np.array([1, 2, 3])
    assert arr >> pipe(np.sum) == 6


def test_chain_left_to_right() -> None:
    assert (3 >> pipe(lambda x: x * 2) >> pipe(lambda x: x - 1)) == 5


def test_tap_runs_side_effect_and_passes_through() -> None:
    seen: list[int] = []
    assert (4 >> tap(seen.append)) == 4
    assert seen == [4]


def test_pipeline_composition_is_reusable() -> None:
    double = pipe(lambda x: x * 2)
    inc = pipe(lambda x: x + 1)
    p = double >> inc
    assert isinstance(p, Pipeline)
    assert len(p) == 2
    assert (1 >> p, 10 >> p) == (3, 21)
    longer = p >> p
    assert len(longer) == 4
    assert (1 >> longer) == 7
    assert next(iter(longer)) is double
    assert p(1) == 3


def test_pipeline_repr_lists_steps() -> None:
    p = pipe(sorted) >> pipe(len)
    text = repr(p)
    assert "1. pipe(sorted)" in text
    assert "2. pipe(len)" in text
    assert repr(Pipeline()) == "Pipeline()"


def test_pipeline_rejects_non_steps() -> None:
    with pytest.raises(TypeError):
        Pipeline(pipe(len)) >> 3  # type: ignore[operator]
