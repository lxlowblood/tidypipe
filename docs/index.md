---
hide:
  - navigation
---

# tidypipe

**R style pipes and dplyr verbs for Python.** Write one pipeline, run it on pandas, Polars or PySpark.

```python
df >> filter(_.age >= 18) >> group_by("city") >> summarize(n=_.name.count())
```

[Get started](getting-started.md){ .md-button .md-button--primary }
[R cheat sheet](r-cheatsheet.md){ .md-button }

## Why tidypipe?

<div class="grid cards" markdown>

-   :material-pipe: **Pipes you already know**

    ---

    `>>` reads like `%>%`. Chain verbs top to bottom, no temporary variables, no bracket soup.

-   :material-swap-horizontal: **One code, three backends**

    ---

    The same pipeline runs on pandas, Polars (eager and lazy) and PySpark. Output keeps the input type.

-   :material-magnify: **Debug in the middle**

    ---

    Drop `peek()` anywhere in a chain to see shape and rows without breaking it.

-   :material-feather: **Tiny footprint**

    ---

    One runtime dependency: [Narwhals](https://narwhals-dev.github.io/narwhals/). Backends are optional extras.

</div>

## Same pipeline, any backend

=== "pandas"

    ```python
    import pandas as pd

    from tidypipe import _, arrange, desc, filter, group_by, mutate, summarize

    df = pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Carol", "Dave"],
            "city": ["NY", "NY", "LA", "LA"],
            "age": [17, 25, 32, 40],
        }
    )

    result = (
        df
        >> filter(_.age >= 18)
        >> mutate(age_next_year=_.age + 1)
        >> group_by("city")
        >> summarize(people=_.name.count(), avg_age=_.age.mean())
        >> arrange(desc("avg_age"))
    )
    print(result)
    ```

=== "Polars"

    ```python
    import polars as pl

    from tidypipe import _, arrange, desc, filter, group_by, mutate, summarize

    df = pl.DataFrame(
        {
            "name": ["Alice", "Bob", "Carol", "Dave"],
            "city": ["NY", "NY", "LA", "LA"],
            "age": [17, 25, 32, 40],
        }
    )

    result = (
        df
        >> filter(_.age >= 18)
        >> mutate(age_next_year=_.age + 1)
        >> group_by("city")
        >> summarize(people=_.name.count(), avg_age=_.age.mean())
        >> arrange(desc("avg_age"))
    )
    print(result)
    ```

=== "PySpark"

    ```python
    from pyspark.sql import SparkSession

    from tidypipe import _, arrange, desc, filter, group_by, mutate, summarize

    spark = SparkSession.builder.master("local[*]").getOrCreate()

    df = spark.createDataFrame(
        [("Alice", "NY", 17), ("Bob", "NY", 25), ("Carol", "LA", 32), ("Dave", "LA", 40)],
        schema=["name", "city", "age"],
    )

    result = (
        df
        >> filter(_.age >= 18)
        >> mutate(age_next_year=_.age + 1)
        >> group_by("city")
        >> summarize(people=_.name.count(), avg_age=_.age.mean())
        >> arrange(desc("avg_age"))
    )
    result.show()
    ```

All three print the same table:

| city | people | avg_age |
|------|-------:|--------:|
| LA   | 2      | 36.0    |
| NY   | 1      | 25.0    |
