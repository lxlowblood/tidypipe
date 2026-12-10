# Backends

| Backend | Input type | Output type | Notes |
|---|---|---|---|
| pandas | `pd.DataFrame` | `pd.DataFrame` | pandas 2.2.2+ |
| Polars | `pl.DataFrame` | `pl.DataFrame` | Polars 1.0+ |
| Polars lazy | `pl.LazyFrame` | `pl.LazyFrame` | Nothing runs until you `.collect()` |
| PySpark | `pyspark.sql.DataFrame` | `pyspark.sql.DataFrame` | PySpark 4.0+, Java 17+ |

Translation is done by [Narwhals](https://narwhals-dev.github.io/narwhals/), which is why the same expression syntax works everywhere. Anything Narwhals supports on a backend, tidypipe supports too.

## Lazy backends

Polars LazyFrame and Spark DataFrame stay lazy through the whole chain. `peek()` collects only the first rows it prints. The minimum versions above are tested in CI with the lowest allowed releases.
