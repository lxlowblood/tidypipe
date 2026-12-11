from collections.abc import Callable
from typing import Any

import narwhals as nw
import narwhals.selectors as ncs
import pytest

from tidypipe import _, across, group_by, mutate, pipe, pull, relocate, select, summarize, tap

from .conftest import to_rows

MakeDf = Callable[[dict[str, list[Any]]], Any]

ORDERS = {
    "store": ["Downtown", "Downtown", "Airport", "Airport"],
    "item": ["Tea", "Cake", "Tea", "Juice"],
    "qty": [2, 1, 5, 3],
    "price": [3.0, 4.5, 3.5, 4.0],
}


@pytest.fixture
def orders(make_df: MakeDf) -> Any:
    return make_df(ORDERS)


def _columns(native: Any) -> list[str]:
    return nw.from_native(native).collect_schema().names()


def _values(series: Any) -> list[Any]:
    return list(nw.from_native(series, series_only=True).to_list())


def test_placeholder_positional() -> None:
    assert (2 >> pipe(pow, 10, _)) == 100


def test_placeholder_keyword() -> None:
    assert ("a" >> pipe(dict, key=_)) == {"key": "a"}


def test_placeholder_inside_containers() -> None:
    assert ([3] >> pipe(sum, [[1], _], [])) == [1, 3]
    assert ("x" >> pipe(lambda d: d, {"k": (_, 1)})) == {"k": ("x", 1)}


def test_placeholder_used_twice() -> None:
    assert (4 >> pipe(lambda a, b: a * b, _, _)) == 16


def test_no_placeholder_still_inserts_first() -> None:
    assert (10 >> pipe(divmod, 3)) == (3, 1)


def test_tap_placeholder() -> None:
    seen: list[tuple[str, int]] = []
    assert (7 >> tap(lambda label, v: seen.append((label, v)), "value", _)) == 7
    assert seen == [("value", 7)]


def test_placeholder_repr() -> None:
    assert repr(pipe(pow, 2, _)) == "pipe(pow, 2, _)"


def test_placeholder_with_dataframe(orders: Any) -> None:
    assert (orders >> pipe(lambda n, df: _columns(df)[:n], 2, _)) == ["store", "item"]


def test_across_single_fn_replaces_in_place(orders: Any) -> None:
    out = orders >> mutate(across(["qty", "price"], lambda c: c * 2))
    row = to_rows(out, ["store", "item"])[0]
    assert (row["qty"], row["price"]) == (6, 8.0)
    assert _columns(out) == list(ORDERS)


def test_across_dict_of_fns_in_summarize(orders: Any) -> None:
    out = (
        orders
        >> group_by("store")
        >> summarize(across(["qty", "price"], {"min": "min", "max": "max"}), n=_.item.count())
    )
    rows = to_rows(out, ["store"])
    assert rows[0] == {
        "store": "Airport",
        "qty_min": 3,
        "price_min": 3.5,
        "qty_max": 5,
        "price_max": 4.0,
        "n": 2,
    }


def test_across_selector_and_template(orders: Any) -> None:
    out = orders >> summarize(across(ncs.numeric(), ["sum"], names="total_{col}"))
    assert to_rows(out) == [{"total_qty": 11, "total_price": 15.0}]


def test_across_grouped_mutate_is_window(orders: Any) -> None:
    out = orders >> group_by("store") >> mutate(across("qty", "sum", names="{col}_store"))
    rows = to_rows(out, ["store", "item"])
    assert [r["qty_store"] for r in rows] == [8, 8, 3, 3]


def test_across_requires_fns() -> None:
    with pytest.raises(ValueError, match="at least one function"):
        across("qty", {})


def test_relocate_front(orders: Any) -> None:
    assert _columns(orders >> relocate("price", "qty")) == ["price", "qty", "store", "item"]


def test_relocate_before_after(orders: Any) -> None:
    assert _columns(orders >> relocate("price", before="item")) == [
        "store",
        "price",
        "item",
        "qty",
    ]
    assert _columns(orders >> relocate("store", after="price")) == [
        "item",
        "qty",
        "price",
        "store",
    ]


def test_relocate_keeps_grouping(orders: Any) -> None:
    out = orders >> group_by("store") >> relocate("qty")
    assert out.keys == ("store",)
    assert _columns(out.data) == ["qty", "store", "item", "price"]


@pytest.mark.parametrize(
    ("args", "kwargs", "error"),
    [
        ((), {}, ValueError),
        (("qty",), {"before": "item", "after": "item"}, ValueError),
        (("nope",), {}, KeyError),
        (("qty",), {"after": "qty"}, ValueError),
    ],
)
def test_relocate_errors(
    orders: Any, args: tuple[str, ...], kwargs: dict[str, str], error: type[Exception]
) -> None:
    with pytest.raises(error):
        orders >> relocate(*args, **kwargs)


def test_pull_by_name_index_and_default(orders: Any) -> None:
    assert sorted(_values(orders >> pull("qty"))) == [1, 2, 3, 5]
    assert sorted(_values(orders >> pull(0))) == ["Airport", "Airport", "Downtown", "Downtown"]
    assert sorted(_values(orders >> pull())) == [3.0, 3.5, 4.0, 4.5]


def test_pull_unknown_column(orders: Any) -> None:
    with pytest.raises(KeyError):
        orders >> pull("nope")


def test_select_kwargs_are_literals(orders: Any) -> None:
    out = orders >> select("item", source="pos", qty2=_.qty * 2)
    assert to_rows(out, ["item", "qty2"])[0] == {"item": "Cake", "source": "pos", "qty2": 2}
