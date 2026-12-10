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

## Joins

```python
orders >> left_join(customers, on="customer_id")
orders >> join(customers, on="customer_id", how="semi")
```

Both frames must be the same backend (for example two Spark DataFrames).
