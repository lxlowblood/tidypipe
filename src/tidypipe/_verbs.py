from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, Literal, cast

import narwhals as nw

from ._core import Step, describe
from ._expr import Desc, to_expr

JoinHow = Literal["inner", "left", "full", "semi", "anti", "cross"]
Frame = nw.DataFrame[Any] | nw.LazyFrame[Any]


@dataclass(frozen=True, slots=True)
class Grouped:
    """A native frame plus grouping keys, produced by ``group_by``."""

    data: Any
    keys: tuple[str, ...]

    def __repr__(self) -> str:
        return f"Grouped(keys={list(self.keys)})\n{self.data!r}"


def _unwrap(data: Any) -> tuple[Frame, tuple[str, ...]]:
    if isinstance(data, Grouped):
        return nw.from_native(data.data), data.keys
    try:
        frame = nw.from_native(data)
    except TypeError as exc:
        raise TypeError(
            f"tidypipe verbs need a pandas, Polars or PySpark frame, got {type(data).__name__}. "
            "Use pipe(func) for other objects."
        ) from exc
    if not isinstance(frame, nw.DataFrame | nw.LazyFrame):
        raise TypeError(f"expected a dataframe, got {type(data).__name__}")
    return cast(Frame, frame), ()


def _wrap(frame: Frame, keys: tuple[str, ...]) -> Any:
    native = frame.to_native()
    return Grouped(native, keys) if keys else native


def _literals(named: dict[str, Any]) -> dict[str, nw.Expr]:
    return {name: to_expr(value) for name, value in named.items()}


def _over(exprs: Sequence[Any], keys: tuple[str, ...]) -> list[Any]:
    if not keys:
        return list(exprs)
    return [e.over(*keys) if isinstance(e, nw.Expr) else e for e in exprs]


def _verb(
    name: str,
    body: Callable[[Frame, tuple[str, ...]], tuple[Frame, tuple[str, ...]]],
    args: tuple[Any, ...] = (),
    kwargs: dict[str, Any] | None = None,
) -> Step:
    def run(data: Any) -> Any:
        frame, keys = _unwrap(data)
        return _wrap(*body(frame, keys))

    return Step(run, describe(name, args, kwargs))


def select(*columns: str | nw.Expr, **named: nw.Expr) -> Step:
    """Keep or compute columns, like ``dplyr::select`` / ``transmute``."""
    return _verb("select", lambda f, k: (f.select(*k, *columns, **named), k), columns, named)


def filter(*predicates: nw.Expr) -> Step:
    """Keep rows where every predicate holds. Grouped frames evaluate per group."""
    return _verb("filter", lambda f, k: (f.filter(*_over(predicates, k)), k), predicates)


filter_ = filter


def mutate(*exprs: nw.Expr, **named: Any) -> Step:
    """Add or replace columns. Plain values become constants; grouped frames use windows."""
    literal = _literals(named)

    def body(f: Frame, k: tuple[str, ...]) -> tuple[Frame, tuple[str, ...]]:
        over_named = dict(zip(literal, _over(list(literal.values()), k), strict=True))
        return f.with_columns(*_over(exprs, k), **over_named), k

    return _verb("mutate", body, exprs, named)


def arrange(*by: str | Desc) -> Step:
    """Sort rows. Wrap a column in ``desc()`` for descending order."""
    names = [b.column if isinstance(b, Desc) else b for b in by]
    descending = [isinstance(b, Desc) for b in by]
    return _verb("arrange", lambda f, k: (f.sort(names, descending=descending), k), by)


def rename(**mapping: str) -> Step:
    """Rename columns with ``new=old`` pairs, like dplyr."""
    old_to_new = {old: new for new, old in mapping.items()}
    return _verb("rename", lambda f, k: (f.rename(old_to_new), k), (), mapping)


def distinct(*columns: str) -> Step:
    """Drop duplicate rows, optionally considering only ``columns``."""
    subset = list(columns) or None
    return _verb("distinct", lambda f, k: (f.unique(subset=subset, keep="any"), k), columns)


def slice_head(n: int = 5) -> Step:
    """Keep the first ``n`` rows."""
    return _verb("slice_head", lambda f, k: (f.head(n), k), (n,))


def group_by(*keys: str) -> Step:
    """Group rows. Following ``mutate``/``filter`` work per group; ``summarize`` collapses."""
    if not keys:
        raise ValueError("group_by needs at least one column")
    return _verb("group_by", lambda f, _k: (f, keys), keys)


def ungroup() -> Step:
    """Drop grouping and return the native frame."""
    return _verb("ungroup", lambda f, _k: (f, ()))


def summarize(**aggregations: Any) -> Step:
    """Collapse to one row per group (or one row overall when ungrouped)."""
    named = _literals(aggregations)

    def body(f: Frame, k: tuple[str, ...]) -> tuple[Frame, tuple[str, ...]]:
        if k:
            return f.group_by(*k).agg(**named), ()
        return f.select(**named), ()

    return _verb("summarize", body, (), aggregations)


summarise = summarize


def count(*keys: str, name: str = "n") -> Step:
    """Count rows per combination of ``keys`` (or in total)."""

    def body(f: Frame, k: tuple[str, ...]) -> tuple[Frame, tuple[str, ...]]:
        by = (*k, *keys)
        if by:
            return f.group_by(*by).agg(nw.len().alias(name)), ()
        return f.select(nw.len().alias(name)), ()

    return _verb("count", body, keys, {"name": name} if name != "n" else {})


def join(
    other: Any,
    on: str | Sequence[str] | None = None,
    how: JoinHow = "left",
    suffix: str = "_right",
) -> Step:
    """Join with another frame of the same backend."""

    def body(f: Frame, k: tuple[str, ...]) -> tuple[Frame, tuple[str, ...]]:
        right = nw.from_native(other)
        if how == "cross":
            return f.join(right, how="cross", suffix=suffix), k  # pyright: ignore[reportArgumentType]
        return f.join(right, on=on, how=how, suffix=suffix), k  # pyright: ignore[reportArgumentType]

    return _verb("join", body, (), {"on": on, "how": how})


def left_join(other: Any, on: str | Sequence[str] | None = None) -> Step:
    """Keep every row of the left frame, like ``dplyr::left_join``."""
    return join(other, on=on, how="left")


def inner_join(other: Any, on: str | Sequence[str] | None = None) -> Step:
    """Keep only rows with a match in both frames, like ``dplyr::inner_join``."""
    return join(other, on=on, how="inner")


def full_join(other: Any, on: str | Sequence[str] | None = None) -> Step:
    """Keep every row from both frames, like ``dplyr::full_join``."""
    return join(other, on=on, how="full")


def anti_join(other: Any, on: str | Sequence[str] | None = None) -> Step:
    """Keep left rows that have no match in ``other``, like ``dplyr::anti_join``."""
    return join(other, on=on, how="anti")


def _preview(frame: Frame, n: int) -> Any:
    if isinstance(frame, nw.DataFrame):
        return frame.head(n).to_native()
    head = frame.head(n)
    for backend in ("polars", "pandas"):
        try:
            return head.collect(backend=backend).to_native()
        except ModuleNotFoundError:
            continue
    return head.collect().to_native()


def _safe_print(text: str) -> None:
    try:
        print(text)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "ascii"
        print(text.encode(encoding, errors="replace").decode(encoding))


def peek(
    n: int = 5, label: str | None = None, printer: Callable[[str], None] = _safe_print
) -> Step:
    """Print a preview mid chain and pass the data through unchanged."""

    def run(data: Any) -> Any:
        frame, keys = _unwrap(data)
        title = f"[{label}] " if label else ""
        if isinstance(frame, nw.DataFrame):
            title += f"{frame.shape[0]} rows x {frame.shape[1]} cols"
        else:
            title += f"lazy, {len(frame.collect_schema())} cols"
        if keys:
            title += f", grouped by {list(keys)}"
        printer(f"{title}\n{_preview(frame, n)}")
        return data

    return Step(run, describe("peek", (), {"n": n, "label": label}))
