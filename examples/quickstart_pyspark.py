from pyspark.sql import SparkSession

from tidypipe import _, arrange, desc, filter, group_by, mutate, summarize

spark = SparkSession.builder.master("local[*]").getOrCreate()

df = spark.createDataFrame(
    [("Alice", "NY", 17), ("Bob", "NY", 25), ("Carol", "LA", 32), ("Dave", "LA", 40)],
    schema=["name", "city", "age"],
)

result = (
    df
    >> filter(_.age >= 18)
    >> mutate(age_next_year=_.age + 1)
    >> group_by("city")
    >> summarize(people=_.name.count(), avg_age=_.age.mean())
    >> arrange(desc("avg_age"))
)
result.show()

spark.stop()
