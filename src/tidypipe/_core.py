from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any


class Step:
    """A single callable stage that can be applied with ``data >> step``."""

    __array_ufunc__ = None
    __slots__ = ("func", "name")

    def __init__(self, func: Callable[[Any], Any], name: str) -> None:
        self.func = func
        self.name = name

    def __call__(self, data: Any) -> Any:
        return self.func(data)

    def __rrshift__(self, data: Any) -> Any:
        return self.func(data)

    def __rshift__(self, other: Step | Pipeline) -> Pipeline:
        return Pipeline(self) >> other

    def __repr__(self) -> str:
        return self.name


class Pipeline:
    """An ordered, reusable sequence of steps."""

    __array_ufunc__ = None
    __slots__ = ("steps",)

    def __init__(self, *steps: Step) -> None:
        self.steps: tuple[Step, ...] = steps

    def __call__(self, data: Any) -> Any:
        for step in self.steps:
            data = step(data)
        return data

    def __rrshift__(self, data: Any) -> Any:
        return self(data)

    def __rshift__(self, other: object) -> Pipeline:
        if isinstance(other, Pipeline):
            return Pipeline(*self.steps, *other.steps)
        if isinstance(other, Step):
            return Pipeline(*self.steps, other)
        return NotImplemented

    def __iter__(self) -> Iterator[Step]:
        return iter(self.steps)

    def __len__(self) -> int:
        return len(self.steps)

    def __repr__(self) -> str:
        if not self.steps:
            return "Pipeline()"
        body = "\n".join(f"  {i}. {step!r}" for i, step in enumerate(self.steps, 1))
        return f"Pipeline(\n{body}\n)"


def describe(
    name: str,
    args: tuple[Any, ...] = (),
    kwargs: dict[str, Any] | None = None,
    prefix: tuple[str, ...] = (),
) -> str:
    parts = [*prefix, *map(repr, args), *(f"{k}={v!r}" for k, v in (kwargs or {}).items())]
    return f"{name}({', '.join(parts)})"


def _func_name(func: Callable[..., Any]) -> str:
    return str(getattr(func, "__qualname__", None) or func)


def pipe(func: Callable[..., Any], *args: Any, **kwargs: Any) -> Step:
    """Call ``func(data, *args, **kwargs)``. Works on any object, like ``%>%`` in R."""
    label = describe("pipe", args, kwargs, prefix=(_func_name(func),))
    return Step(lambda data: func(data, *args, **kwargs), label)


def tap(func: Callable[..., Any], *args: Any, **kwargs: Any) -> Step:
    """Run ``func(data, ...)`` for its side effect and pass ``data`` through, like ``%T>``."""

    def run(data: Any) -> Any:
        func(data, *args, **kwargs)
        return data

    return Step(run, describe("tap", args, kwargs, prefix=(_func_name(func),)))
