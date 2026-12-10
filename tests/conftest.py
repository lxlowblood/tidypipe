from collections.abc import Callable, Iterator
from typing import Any

import narwhals as nw
import pytest

from tidypipe import Grouped

BACKENDS = ["pandas", "polars", "polars_lazy", "pyspark"]


@pytest.fixture(scope="session")
def spark() -> Iterator[Any]:
    pyspark_sql = pytest.importorskip("pyspark.sql")
    session = pyspark_sql.SparkSession.builder.master("local[1]").appName("tidypipe").getOrCreate()
    session.sparkContext.setLogLevel("ERROR")
    yield session
    session.stop()


@pytest.fixture(params=BACKENDS)
def make_df(request: pytest.FixtureRequest) -> Callable[[dict[str, list[Any]]], Any]:
    backend: str = request.param

    def factory(data: dict[str, list[Any]]) -> Any:
        if backend == "pandas":
            return pytest.importorskip("pandas").DataFrame(data)
        if backend == "polars":
            return pytest.importorskip("polars").DataFrame(data)
        if backend == "polars_lazy":
            return pytest.importorskip("polars").LazyFrame(data)
        spark = request.getfixturevalue("spark")
        pd = pytest.importorskip("pandas")
        return spark.createDataFrame(pd.DataFrame(data))

    return factory


def to_rows(native: Any, sort_by: list[str] | None = None) -> list[dict[str, Any]]:
    """Materialise any supported native frame into sorted plain dict rows."""
    if isinstance(native, Grouped):
        native = native.data
    frame = nw.from_native(native)
    if isinstance(frame, nw.LazyFrame):
        try:
            frame = frame.collect()
        except ModuleNotFoundError:
            frame = frame.collect(backend="pandas")
    rows: list[dict[str, Any]] = frame.rows(named=True)
    if sort_by:
        rows.sort(key=lambda r: tuple(r[c] for c in sort_by))
    return rows
