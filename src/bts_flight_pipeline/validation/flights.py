from datetime import date

import polars as pl

from bts_flight_pipeline.models import ValidationError


def validate_flight_month(lf: pl.LazyFrame) -> date:
    pairs = (
        lf.select(
            pl.col("FlightDate").str.slice(0, 7).alias("date_month"),
            (pl.col("Year") + pl.lit("-") + pl.col("Month").str.zfill(2)).alias(
                "column_month"
            ),
        )
        .unique()
        .collect()
    )

    date_months = set(pairs["date_month"].drop_nulls())
    column_months = set(pairs["column_month"].drop_nulls())

    if len(date_months) != 1 or date_months != column_months:
        raise ValidationError(
            reason="inconsistent months",
            message=f"Inconsistent months: FlightDate={sorted(date_months)}, Year-Month={sorted(column_months)}",
        )

    return date.fromisoformat(f"{next(iter(date_months))}-01")
