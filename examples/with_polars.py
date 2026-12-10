import polars as pl
from data import REGIONS, SALES
from report import build_report

from tidypipe import slice_head

sales = pl.DataFrame(SALES)
regions = pl.DataFrame(REGIONS)
print(sales >> build_report(regions))

lazy_result = sales.lazy() >> build_report(regions.lazy()) >> slice_head(2)
print(type(lazy_result).__name__)
print(lazy_result.collect())
