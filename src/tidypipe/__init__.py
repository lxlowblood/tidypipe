"""R style pipes and dplyr verbs for pandas, Polars and PySpark."""

from importlib.metadata import version

from ._core import Pipeline, Step, pipe, tap
from ._expr import _, case_when, desc, if_else
from ._verbs import (
    Grouped,
    anti_join,
    arrange,
    count,
    distinct,
    filter,
    filter_,
    full_join,
    group_by,
    inner_join,
    join,
    left_join,
    mutate,
    peek,
    rename,
    select,
    slice_head,
    summarise,
    summarize,
    ungroup,
)

__version__ = version("tidypipe")
__all__ = [
    "Grouped",
    "Pipeline",
    "Step",
    "_",
    "__version__",
    "anti_join",
    "arrange",
    "case_when",
    "count",
    "desc",
    "distinct",
    "filter",
    "filter_",
    "full_join",
    "group_by",
    "if_else",
    "inner_join",
    "join",
    "left_join",
    "mutate",
    "peek",
    "pipe",
    "rename",
    "select",
    "slice_head",
    "summarise",
    "summarize",
    "tap",
    "ungroup",
]
