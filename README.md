# tidypipe

[![PyPI](https://img.shields.io/pypi/v/tidypipe)](https://pypi.org/project/tidypipe/)
[![Python](https://img.shields.io/pypi/pyversions/tidypipe)](https://pypi.org/project/tidypipe/)
[![CI](https://github.com/lxlowblood/tidypipe/actions/workflows/ci.yml/badge.svg)](https://github.com/lxlowblood/tidypipe/actions/workflows/ci.yml)
[![Docs](https://github.com/lxlowblood/tidypipe/actions/workflows/docs.yml/badge.svg)](https://lxlowblood.github.io/tidypipe/)
[![Downloads](https://static.pepy.tech/badge/tidypipe/month)](https://pepy.tech/project/tidypipe)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

R style pipes (`%>%`) and dplyr verbs for Python. **One syntax, the same code on pandas, Polars and PySpark.**

📖 Documentation: https://lxlowblood.github.io/tidypipe/

```python
from tidypipe import _, arrange, case_when, desc, filter, group_by, mutate, peek, summarize

report = (
    sales
    >> filter(_.amount > 0)
    >> mutate(size=case_when((_.amount > 1000, "big"), (_.amount > 100, "mid"), default="small"))
    >> peek()
    >> group_by("region", "size")
    >> summarize(n=_.amount.count(), revenue=_.amount.sum())
    >> arrange("region", desc("revenue"))
)
```

`sales` can be a pandas DataFrame, a Polars DataFrame or LazyFrame, or a Spark DataFrame. The result has the same type, so the rest of your code does not change. Backend translation is done by [Narwhals](https://narwhals-dev.github.io/narwhals/).

## Install

```bash
uv add "tidypipe[polars]"     # or [pandas], [pyspark]
pip install "tidypipe[pandas]"
```

## R to Python cheat sheet

| R (dplyr / magrittr) | tidypipe |
|---|---|
| `df %>% f(y)` | `df >> pipe(f, y)` |
| `df %T>% print` | `df >> tap(print)` |
| `filter(df, age > 18)` | `df >> filter(_.age > 18)` |
| `select(name, age)` | `select("name", "age")` |
| `mutate(bmi = w / h^2)` | `mutate(bmi=_.w / _.h**2)` |
| `transmute(x = a + 1)` | `select(x=_.a + 1)` |
| `rename(new = old)` | `rename(new="old")` |
| `arrange(city, desc(age))` | `arrange("city", desc("age"))` |
| `distinct(city)` | `distinct("city")` |
| `slice_head(n = 3)` | `slice_head(3)` |
| `group_by(city) %>% summarise(n = n())` | `group_by("city") >> summarize(n=_.city.count())` |
| `count(city)` | `count("city")` |
| `group_by(g) %>% mutate(m = mean(x))` | `group_by("g") >> mutate(m=_.x.mean())` |
| `ungroup()` | `ungroup()` |
| `left_join(b, by = "k")` | `left_join(b, on="k")` |
| `inner_join`, `full_join`, `anti_join` | same names |
| `df %>% f(y, .)` | `df >> pipe(f, y, _)` |
| `mutate(across(c(a, b), ~ .x * 2))` | `mutate(across(["a", "b"], lambda c: c * 2))` |
| `summarise(across(where(is.numeric), list(min = min, max = max)))` | `summarize(across(ncs.numeric(), ["min", "max"]))` |
| `pull(x)` | `pull("x")` |
| `relocate(x, .after = y)` | `relocate("x", after="y")` |
| `case_when(x > 1 ~ "a", TRUE ~ "b")` | `case_when((_.x > 1, "a"), default="b")` |
| `ifelse(x > 1, "a", "b")` | `if_else(_.x > 1, "a", "b")` |

`ncs` is `import narwhals.selectors as ncs`. `_.col`, `_["col with space"]` and `_("a", "b")` are [Narwhals expressions](https://narwhals-dev.github.io/narwhals/api-reference/expr/), so methods like `.mean()`, `.str.contains()` or `.dt.year()` work everywhere. `filter_` and `summarise` are aliases. Plain values in `mutate`, `select` and `summarize` keyword arguments are constants, so `mutate(source="crm")` adds a text column.

## Reusable pipelines

Verbs chained without data become a pipeline you can name, print and reuse:

```python
clean = filter(_.age >= 18) >> mutate(adult=True) >> select("name", "adult")
print(clean)
# Pipeline(
#   1. filter(col(age).__ge__(18))
#   2. mutate(adult=True)
#   3. select('name', 'adult')
# )
pandas_out = pdf >> clean
spark_out = sdf >> clean
```

## Pipe anything

`pipe` and `tap` work on any Python object, not only dataframes:

```python
words = "b,a,c" >> pipe(str.split, ",") >> pipe(sorted)  # ['a', 'b', 'c']
```

Like magrittr's `.`, a bare `_` in the arguments marks where the data goes (also inside a list, tuple or dict). Without `_`, the data is the first argument:

```python
2 >> pipe(pow, 10, _)                  # pow(10, 2) = 100
df >> pipe(pd.concat, [history, _])    # pd.concat([history, df])
df >> pipe(model.fit, X=_, y=labels)   # keyword works too
```

## Debugging

`peek(n=5, label=None)` prints the shape (or schema for lazy frames), grouping and the first rows, then passes the data through unchanged.

## Examples

Runnable scripts in [examples/](examples/): one shared pipeline ([report.py](examples/report.py)) applied to [pandas](examples/with_pandas.py), [Polars eager and lazy](examples/with_polars.py) and [PySpark](examples/with_pyspark.py). Run from the `examples` folder, e.g. `uv run python with_polars.py`.

## Keyboard shortcut

Get RStudio's **Ctrl+Shift+M** for ` >> ` in VS Code, JupyterLab and PyCharm: see [docs/shortcuts.md](docs/shortcuts.md).

## Release

Push a tag like `v0.1.0`. The [release workflow](.github/workflows/release.yml) builds, tests and publishes to PyPI with Trusted Publishing (no API token).

## Develop

```bash
uv sync --all-extras
uv run ruff check && uv run pyright && uv run pytest
```

PySpark tests need Java 17+.

Docs preview: `uv run --group docs zensical serve`, then open http://localhost:8000.

## License

MIT
