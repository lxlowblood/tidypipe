import pandas as pd
from data import REGIONS, SALES
from report import build_report

from tidypipe import _, count, filter, pipe

sales = pd.DataFrame(SALES)
regions = pd.DataFrame(REGIONS)

report = build_report(regions)
print(report)
print(sales >> report)

print(sales >> filter(_.product == "Coffee") >> count("region"))
print(sales >> pipe(pd.DataFrame.describe))
