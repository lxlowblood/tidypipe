# tidypipe API design (draft v0)

## Goal
One R style pipe syntax that runs unchanged on pandas, Polars (eager and lazy) and PySpark.
Narwhals does the backend translation; tidypipe only owns the syntax layer.

## Target usage

```python
from tidypipe import _, arrange, desc, filter, group_by, mutate, peek, select, summarize

out = (
    df
    >> filter(_.age > 18)
    >> mutate(bmi=_.weight / _.height**2)
    >> peek()
    >> group_by("city")
    >> summarize(n=_.id.count(), avg_bmi=_.bmi.mean())
    >> arrange(desc("avg_bmi"))
)
```

`out` has the same native type as `df` (pandas in, pandas out; Spark in, Spark out).

## Decisions

| Topic | Decision | Why |
|---|---|---|
| Operator | `>>` | Verified: pandas, Polars DataFrame/LazyFrame/Series and Spark DataFrame do not define `__rshift__`, so `df >> verb` always reaches `verb.__rrshift__` |
| Column reference | `_.col` returns a Narwhals expression | Free arithmetic, comparisons and methods from Narwhals |
| Backend detection | `nw.from_native(df)` then `.to_native()` at the end of each verb | Zero config for the user |
| Lazy pipelines | `verb >> verb` returns a `Pipeline` that can be reused: `df >> clean` | Same core, no extra cost |
| Generic pipe | `x >> pipe(f, *args, **kwargs)` calls `f(x, *args, **kwargs)` | Works on any object, not only dataframes |
| Debug | `peek(n=5)` prints shape and head, `tap(f)` runs a side effect; both return input unchanged | R `%T>` equivalent |
| NumPy safety | verbs set `__array_ufunc__ = None` | Stops NumPy arrays from broadcasting `>>` element wise |
| Python | 3.11+ | Matches Narwhals and PySpark 4 |
| Runtime deps | `narwhals` only; backends are extras | `pip install tidypipe[polars]` |

## Resolved
1. `filter` shadows the builtin on import; `filter_` alias exported too.
2. magrittr `.` placeholder for `pipe()` deferred to v0.2.
3. Ctrl+Shift+M shortcut ships as editor config snippets (docs/shortcuts.md), no extension.
4. Grouping is carried by a small `Grouped` wrapper; `mutate`/`filter` on it become window expressions (`.over`), `summarize`/`count`/`ungroup` drop it.
5. Non expression keyword values in `mutate`/`select`/`summarize` are literals (dplyr semantics).

## Ideas for v0.2
- magrittr style placeholder in `pipe()`
- `pull`, `slice_tail`, `relocate`, `across`
- JupyterLab extension if the settings snippet proves fragile

## Known risk
PySpark 4.x warns that pandas 3 is not fully supported. Tests pass; watch for breakage when converting Spark to pandas.
