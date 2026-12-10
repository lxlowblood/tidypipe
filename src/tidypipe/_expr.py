from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import narwhals as nw


class ColumnRef:
    """``_.name``, ``_["name"]`` or ``_("a", "b")`` build Narwhals column expressions."""

    __slots__ = ()

    def __getattr__(self, name: str) -> nw.Expr:
        if name.startswith("__"):
            raise AttributeError(name)
        return nw.col(name)

    def __getitem__(self, name: str) -> nw.Expr:
        return nw.col(name)

    def __call__(self, *names: str) -> nw.Expr:
        return nw.col(*names)

    def __repr__(self) -> str:
        return "_"


_ = ColumnRef()


@dataclass(frozen=True, slots=True)
class Desc:
    column: str


def desc(column: str) -> Desc:
    """Mark a column for descending order in ``arrange``."""
    return Desc(column)


def to_expr(value: Any) -> nw.Expr:
    """Treat anything that is not an expression as a literal, like dplyr."""
    return value if isinstance(value, nw.Expr) else nw.lit(value)


def if_else(condition: nw.Expr, true: Any, false: Any) -> nw.Expr:
    """Vectorised ``ifelse``: ``true`` where ``condition`` holds, otherwise ``false``."""
    return nw.when(condition).then(to_expr(true)).otherwise(to_expr(false))


def case_when(*cases: tuple[nw.Expr, Any], default: Any = None) -> nw.Expr:
    """Vectorised ``case_when``: the first matching ``(condition, value)`` pair wins.

    Rows that match nothing get ``default``, or null when ``default`` is ``None``.
    """
    if not cases:
        raise ValueError("case_when needs at least one (condition, value) pair")
    *head, (last_cond, last_value) = cases
    result: nw.Expr = nw.when(last_cond).then(to_expr(last_value))
    if default is not None:
        result = nw.when(last_cond).then(to_expr(last_value)).otherwise(to_expr(default))
    for condition, value in reversed(head):
        result = nw.when(condition).then(to_expr(value)).otherwise(result)
    return result
