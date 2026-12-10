import io
import sys
from collections.abc import Callable
from typing import Any

import pytest

from tidypipe import (
    Grouped,
    _,
    anti_join,
    arrange,
    case_when,
    count,
    desc,
    distinct,
    filter,
    filter_,
    full_join,
    group_by,
    if_else,
    inner_join,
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

from .conftest import to_rows

MakeDf = Callable[[dict[str, list[Any]]], Any]

PEOPLE = {
    "name": ["Alice", "Bob", "Carol", "Dave", "Eve"],
    "city": ["Austin", "Austin", "Seattle", "Seattle", "Seattle"],
    "age": [17, 25, 32, 40, 19],
    "score": [5.0, 7.0, 9.0, 6.0, 8.0],
}


@pytest.fixture
def people(make_df: MakeDf) -> Any:
    return make_df(PEOPLE)


def test_output_keeps_native_type(people: Any) -> None:
    assert type(people >> filter(_.age > 18)) is type(people)


def test_filter(people: Any) -> None:
    out = people >> filter(_.age > 18, _.city == "Seattle")
    assert [r["name"] for r in to_rows(out, ["name"])] == ["Carol", "Dave", "Eve"]


def test_filter_alias_is_same_function() -> None:
    assert filter_ is filter


def test_select_and_rename(people: Any) -> None:
    out = people >> select("name", older=_.age + 1) >> rename(who="name")
    assert to_rows(out, ["who"])[0] == {"who": "Alice", "older": 18}


def test_mutate_kwargs_and_exprs(people: Any) -> None:
    out = people >> mutate((_.score * 10).alias("pct"), adult=_.age >= 18)
    row = to_rows(out, ["name"])[0]
    assert (row["pct"], row["adult"]) == (50.0, False)


def test_arrange_desc_and_slice_head(people: Any) -> None:
    out = people >> arrange("city", desc("age")) >> slice_head(3)
    rows = to_rows(out)
    assert len(rows) == 3
    assert {r["name"] for r in rows} == {"Bob", "Alice", "Dave"}


def test_distinct(people: Any) -> None:
    assert len(to_rows(people >> distinct("city"))) == 2
    assert len(to_rows(people >> distinct())) == 5


def test_group_by_summarize(people: Any) -> None:
    out = people >> group_by("city") >> summarize(n=_.name.count(), avg=_.score.mean())
    assert to_rows(out, ["city"]) == [
        {"city": "Austin", "n": 2, "avg": 6.0},
        {"city": "Seattle", "n": 3, "avg": pytest.approx(23 / 3)},
    ]


def test_summarise_alias_and_ungrouped(people: Any) -> None:
    out = people >> summarise(total=_.age.sum())
    assert to_rows(out) == [{"total": 133}]


def test_grouped_mutate_is_window(people: Any) -> None:
    out = people >> group_by("city") >> mutate(city_max=_.age.max()) >> ungroup()
    assert not isinstance(out, Grouped)
    rows = to_rows(out, ["name"])
    assert [r["city_max"] for r in rows] == [25, 25, 40, 40, 40]


def test_grouped_filter_per_group(people: Any) -> None:
    out = people >> group_by("city") >> filter(_.score == _.score.max())
    assert isinstance(out, Grouped)
    assert [r["name"] for r in to_rows(out, ["name"])] == ["Bob", "Carol"]


def test_grouped_select_keeps_keys(people: Any) -> None:
    out = people >> group_by("city") >> select("name")
    assert set(to_rows(out)[0]) == {"city", "name"}


def test_count(people: Any) -> None:
    assert to_rows(people >> count("city"), ["city"]) == [
        {"city": "Austin", "n": 2},
        {"city": "Seattle", "n": 3},
    ]
    assert to_rows(people >> count(name="rows")) == [{"rows": 5}]
    grouped = people >> group_by("city") >> count()
    assert len(to_rows(grouped)) == 2


def test_case_when_and_if_else(people: Any) -> None:
    out = people >> mutate(
        band=case_when((_.age < 18, "kid"), (_.age < 35, "young"), default="senior"),
        nodefault=case_when((_.age > 35, "x")),
        pass_=if_else(_.score >= 7, "yes", "no"),
    )
    rows = to_rows(out, ["name"])
    assert [r["band"] for r in rows] == ["kid", "young", "young", "senior", "young"]
    assert [r["pass_"] for r in rows] == ["no", "yes", "yes", "no", "yes"]
    assert rows[3]["nodefault"] == "x"
    assert rows[0]["nodefault"] in (None,) or rows[0]["nodefault"] != rows[0]["nodefault"]


def test_case_when_requires_cases() -> None:
    with pytest.raises(ValueError, match="at least one"):
        case_when()


def test_joins(make_df: MakeDf) -> None:
    left = make_df({"k": [1, 2, 3], "a": ["x", "y", "z"]})
    right = make_df({"k": [2, 3, 4], "b": [20, 30, 40]})
    assert len(to_rows(left >> inner_join(right, on="k"))) == 2
    assert len(to_rows(left >> left_join(right, on="k"))) == 3
    assert len(to_rows(left >> full_join(right, on="k"))) == 4
    assert to_rows(left >> anti_join(right, on="k")) == [{"k": 1, "a": "x"}]


def test_reusable_pipeline_across_frames(make_df: MakeDf) -> None:
    clean = filter(_.age >= 18) >> group_by("city") >> summarize(n=_.age.count())
    out = make_df(PEOPLE) >> clean
    assert to_rows(out, ["city"]) == [{"city": "Austin", "n": 1}, {"city": "Seattle", "n": 3}]
    assert "1. filter(" in repr(clean)


def test_peek_prints_and_passes_through(people: Any) -> None:
    lines: list[str] = []
    out = people >> group_by("city") >> peek(2, label="step", printer=lines.append)
    assert isinstance(out, Grouped)
    assert lines[0].startswith("[step] ")
    assert "grouped by ['city']" in lines[0]


def test_verbs_reject_non_frames() -> None:
    with pytest.raises(TypeError, match="pipe"):
        [1, 2] >> filter(_.a > 1)


def test_group_by_requires_keys() -> None:
    with pytest.raises(ValueError, match="at least one"):
        group_by()


def test_plain_values_are_literals(people: Any) -> None:
    out = people >> mutate(flag=True, tag="x", one=1) >> select("name", "flag", "tag", "one")
    assert to_rows(out, ["name"])[0] == {"name": "Alice", "flag": True, "tag": "x", "one": 1}


def test_peek_survives_narrow_console_encoding(
    people: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw = io.BytesIO()
    console = io.TextIOWrapper(raw, encoding="cp1252", errors="strict")
    monkeypatch.setattr(sys, "stdout", console)
    out = people >> peek(label="\u2502 box")
    console.flush()
    assert out is people
    assert b"box" in raw.getvalue()
