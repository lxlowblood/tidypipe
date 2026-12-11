# R cheat sheet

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
| `n()` | `_.col.count()` or `count()` |
| `mean(x, na.rm = TRUE)` | `_.x.mean()` (nulls skipped) |
| `str_detect(s, "a")` | `_.s.str.contains("a")` |
| `year(d)` | `_.d.dt.year()` |
| RStudio Ctrl+Shift+M | [same shortcut](shortcuts.md) |

`ncs` is `import narwhals.selectors as ncs`.
