# Pipelines, pipe, tap and peek

## Reusable pipelines

Verbs chained without data form a `Pipeline`. Name it, print it, apply it to any frame:

```python
from tidypipe import _, filter, mutate, select

clean = filter(_.age >= 18) >> mutate(adult=True) >> select("name", "adult")

print(clean)  # numbered list of steps
pandas_out = pdf >> clean
spark_out = sdf >> clean
clean_and_more = clean >> select("name")  # pipelines compose
```

## `pipe`: any function

`pipe(func, *args, **kwargs)` calls `func(data, *args, **kwargs)`. It works on any object, not only frames:

```python
from tidypipe import pipe

"b,a,c" >> pipe(str.split, ",") >> pipe(sorted)  # ['a', 'b', 'c']
df >> pipe(pd.DataFrame.describe)
```

### The `_` placeholder (magrittr `.`)

A bare `_` in the arguments marks where the data goes, so it does not have to be the first argument. It also works inside a list, tuple or dict, and can appear more than once. When `_` appears anywhere, the data is not added as the first argument.

```python
2 >> pipe(pow, 10, _)                   # pow(10, 2) -> 100
df >> pipe(pd.concat, [history, _])     # pd.concat([history, df])
df >> pipe(train, model=m, data=_)      # keyword argument
```

`_.col` (with an attribute) is still a column expression; only the bare `_` is the placeholder. `tap` supports the placeholder too.

## `tap`: side effects

`tap(func)` runs `func(data)` and passes `data` through unchanged, like `%T>`:

```python
df >> tap(lambda d: d.to_csv("checkpoint.csv")) >> filter(_.x > 0)
spark_df >> tap(lambda d: d.explain()) >> ...
```

## `peek`: look inside a chain

```python
df >> mutate(z=_.x * 2) >> peek(3, label="after z") >> summarize(total=_.z.sum())
```

prints `[after z] 100 rows x 3 cols` and the first 3 rows. For lazy frames (Polars LazyFrame, Spark) it shows the column count and collects only the first rows.
