# Getting started

## Install

Pick the backend you use. tidypipe itself only needs Narwhals.

=== "uv"

    ```bash
    uv add "tidypipe[pandas]"
    uv add "tidypipe[polars]"
    uv add "tidypipe[pyspark]"
    ```

=== "pip"

    ```bash
    pip install "tidypipe[pandas]"
    pip install "tidypipe[polars]"
    pip install "tidypipe[pyspark]"
    ```

Requirements: Python 3.11+. PySpark needs Java 17 or newer.

## Three ideas

1. **`>>` is the pipe.** `x >> f` means "give `x` to `f`", like `x %>% f` in R.
2. **`_` refers to columns.** `_.age`, `_["first name"]` or `_("a", "b")`. These are [Narwhals expressions](https://narwhals-dev.github.io/narwhals/api-reference/expr/), so `.mean()`, `.str.contains()`, `.dt.year()` and friends all work.
3. **Verbs return the same type you gave them.** pandas in, pandas out. Spark in, Spark out.

## First pipeline

```python
import polars as pl

from tidypipe import _, filter, mutate, select

people = pl.DataFrame({"name": ["Alice", "Bob"], "height": [1.70, 1.82], "weight": [60, 85]})

people >> mutate(bmi=_.weight / _.height**2) >> filter(_.bmi < 25) >> select("name", "bmi")
```

Next: the [verbs guide](guide/verbs.md), or the [R cheat sheet](r-cheatsheet.md) if you come from dplyr.
