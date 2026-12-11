from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, cast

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


ExprFn = Callable[[nw.Expr], nw.Expr] | str


def _apply(fn: ExprFn, expr: nw.Expr) -> nw.Expr:
    return getattr(expr, fn)() if isinstance(fn, str) else fn(expr)


def _fn_name(fn: ExprFn) -> str:
    return fn if isinstance(fn, str) else getattr(fn, "__name__", "fn")


def across(
    columns: str | Sequence[str] | nw.Expr,
    fns: ExprFn | Sequence[ExprFn] | Mapping[str, ExprFn],
    names: str | None = None,
) -> list[nw.Expr]:
    """Apply the same function(s) to many columns, like ``dplyr::across``.

    ``columns`` is a name, a list of names, or a Narwhals selector such as
    ``narwhals.selectors.numeric()``. ``fns`` is a function taking an expression,
    a method name like ``"mean"``, or a list or ``{name: fn}`` dict of those.
    ``names`` is a template with ``{col}`` and ``{fn}``; it defaults to ``"{col}"``
    for one function (replace in place) and ``"{col}_{fn}"`` for several.
    """
    if isinstance(columns, nw.Expr):
        base = columns
    else:
        base = nw.col(columns) if isinstance(columns, str) else nw.col(*columns)
    if isinstance(fns, Mapping):
        named = dict(cast("Mapping[str, ExprFn]", fns))
    elif isinstance(fns, str) or callable(fns):
        named = {_fn_name(fns): fns}
    else:
        named = {_fn_name(fn): fn for fn in fns}
    if not named:
        raise ValueError("across needs at least one function")
    template = names or ("{col}" if len(named) == 1 else "{col}_{fn}")
    exprs: list[nw.Expr] = []
    for label, fn in named.items():
        expr = _apply(fn, base)
        if template != "{col}":
            expr = expr.name.map(lambda col, label=label: template.format(col=col, fn=label))
        exprs.append(expr)
    return exprs
