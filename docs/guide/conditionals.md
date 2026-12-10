# Conditionals

## `case_when`

First matching condition wins. Rows that match nothing get `default`, or null when there is no default.

```python
from tidypipe import _, case_when, mutate

df >> mutate(
    size=case_when(
        (_.revenue >= 50, "big"),
        (_.revenue >= 15, "medium"),
        default="small",
    )
)
```

## `if_else`

```python
from tidypipe import _, if_else, mutate

df >> mutate(status=if_else(_.score >= 5, "pass", "fail"))
```

Values can be literals or expressions, for example `if_else(_.a > _.b, _.a, _.b)`.
