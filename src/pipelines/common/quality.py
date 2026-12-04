from functools import reduce
from operator import and_

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def filter_valid_records(
    df: DataFrame,
    expectations: dict[str, str],
) -> DataFrame:
    if not expectations:
        return df

    condition = reduce(
        and_,
        [F.expr(rule) for rule in expectations.values()],
    )

    return df.filter(condition)
