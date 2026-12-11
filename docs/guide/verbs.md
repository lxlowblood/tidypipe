# Verbs

Every verb works on pandas, Polars (eager and lazy) and PySpark frames.

| Verb | What it does |
|---|---|
| `select("a", "b", c=_.x + 1)` | Keep or compute columns (`transmute` style when you pass keyword arguments) |
| `filter(_.x > 1, _.y == "a")` | Keep rows where every condition holds. Alias: `filter_` |
| `mutate(z=_.x * 2)` | Add or replace columns |
| `rename(new="old")` | Rename columns, dplyr order |
| `arrange("a", desc("b"))` | Sort rows |
| `distinct("a")` | Drop duplicate rows |
| `relocate("a", after="b")` | Move columns to the front, or `before=` / `after=` another column |
| `pull("a")` | Extract one column as a native Series (name or position, default last) |
| `slice_head(5)` | First rows |
| `group_by("a")` / `ungroup()` | Start or drop grouping |
| `summarize(n=_.x.count())` | One row per group. Alias: `summarise` |
| `count("a", name="n")` | Rows per group |
| `left_join`, `inner_join`, `full_join`, `anti_join`, `join` | Combine two frames of the same backend |

## Plain values are constants

Keyword arguments that are not expressions become literal columns, like in dplyr:

```python
df >> mutate(source="crm", active=True)
```

## `across`: one function, many columns

`across(columns, fns, names=None)` returns a list of expressions for `mutate`, `select` or `summarize`.

```python
import narwhals.selectors as ncs
from tidypipe import across

df >> mutate(across(["qty", "price"], lambda c: c.round(1)))          # replace in place
df >> group_by("store") >> summarize(across(["qty", "price"], ["min", "max"]))
# columns: store, qty_min, price_min, qty_max, price_max
df >> summarize(across(ncs.numeric(), {"avg": "mean"}, names="{fn}_{col}"))
```

* `columns`: a name, a list of names, or a [Narwhals selector](https://narwhals-dev.github.io/narwhals/api-reference/selectors/).
* `fns`: a function taking an expression, a method name like `"mean"`, a list of those, or a `{label: fn}` dict.
* `names`: template with `{col}` and `{fn}`. Default `"{col}"` for one function, `"{col}_{fn}"` for several.

On grouped frames `mutate(across(...))` becomes a window per group, like any other `mutate`.

## `pull`

`pull` ends a chain and returns a Series in the native library (pandas or Polars). Lazy frames (Polars LazyFrame, Spark) are collected first, to Polars if it is installed, otherwise pandas. Use it on small results.

```python
top_regions = df >> arrange(desc("revenue")) >> slice_head(3) >> pull("region")
```

## Joins

```python
orders >> left_join(customers, on="customer_id")
orders >> join(customers, on="customer_id", how="semi")
```

Both frames must be the same backend (for example two Spark DataFrames).
