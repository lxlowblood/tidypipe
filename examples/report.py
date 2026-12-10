from tidypipe import (
    Pipeline,
    _,
    arrange,
    case_when,
    desc,
    filter,
    group_by,
    left_join,
    mutate,
    peek,
    select,
    summarize,
)


def build_report(regions: object) -> Pipeline:
    """One pipeline, reused unchanged for pandas, Polars and PySpark."""
    return (
        mutate(revenue=_.qty * _.price)
        >> filter(_.qty > 1)
        >> mutate(
            size=case_when(
                (_.revenue >= 50, "big"),
                (_.revenue >= 15, "medium"),
                default="small",
            )
        )
        >> peek(3, label="after mutate")
        >> group_by("region")
        >> mutate(share=_.revenue / _.revenue.sum())
        >> summarize(orders=_.order_id.count(), revenue=_.revenue.sum(), top_share=_.share.max())
        >> left_join(regions, on="region")
        >> select("region", "manager", "orders", "revenue", "top_share")
        >> arrange(desc("revenue"))
    )
