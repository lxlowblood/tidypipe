# Grouping

`group_by` remembers the keys and changes how the next verbs behave, like dplyr.

| After `group_by` | Behaviour |
|---|---|
| `summarize` | One row per group, grouping dropped |
| `count` | Rows per group, grouping dropped |
| `mutate` | Window function: aggregates are computed per group, row count unchanged |
| `filter` | Conditions evaluated per group |
| `select` | Keys are always kept |
| `arrange`, `slice_head`, `distinct` | Applied to the whole frame, grouping kept |
| `ungroup()` | Returns the plain native frame |

```python
import pandas as pd

from tidypipe import _, filter, group_by, mutate, ungroup

scores = pd.DataFrame(
    {"team": ["A", "A", "B", "B"], "player": ["Ann", "Ben", "Cid", "Dot"], "pts": [10, 30, 20, 5]}
)

best = scores >> group_by("team") >> filter(_.pts == _.pts.max()) >> ungroup()
share = scores >> group_by("team") >> mutate(share=_.pts / _.pts.sum()) >> ungroup()
```

While grouped, the value flowing through the pipe is a small `Grouped` wrapper. Use `ungroup()` (or `summarize`/`count`) to get the native frame back.
