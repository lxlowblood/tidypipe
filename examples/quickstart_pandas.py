import pandas as pd

from tidypipe import _, arrange, desc, filter, group_by, mutate, summarize

df = pd.DataFrame(
    {
        "name": ["Alice", "Bob", "Carol", "Dave"],
        "city": ["NY", "NY", "LA", "LA"],
        "age": [17, 25, 32, 40],
    }
)

result = (
    df
    >> filter(_.age >= 18)
    >> mutate(age_next_year=_.age + 1)
    >> group_by("city")
    >> summarize(people=_.name.count(), avg_age=_.age.mean())
    >> arrange(desc("avg_age"))
)
print(result)
