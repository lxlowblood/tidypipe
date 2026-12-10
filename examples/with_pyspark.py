import pandas as pd
from data import REGIONS, SALES
from pyspark.sql import SparkSession
from report import build_report

from tidypipe import _, filter, tap

spark = SparkSession.builder.master("local[*]").appName("tidypipe-demo").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

sales = spark.createDataFrame(pd.DataFrame(SALES))
regions = spark.createDataFrame(pd.DataFrame(REGIONS))

result = sales >> build_report(regions)
result.show()

(sales >> filter(_.region == "South") >> tap(lambda df: df.explain())).show()

spark.stop()
