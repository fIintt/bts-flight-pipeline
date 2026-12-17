from datetime import date

import polars as pl

from bts_flight_pipeline.errors import ValidationError

_MIN_YEAR = 1987  # BTS on-time performance data starts in 1987


def validate_flight_month(lf: pl.LazyFrame) -> date:
    df = lf.select(
        pl.col("Year").cast(pl.Int16, strict=False),
        pl.col("Month").cast(pl.Int8, strict=False),
    ).collect()

    if df.height == 0:
        raise ValidationError("file has no rows", reason="empty file")

    invalid_year = df["Year"].null_count()
    invalid_month = df["Month"].null_count()

    if invalid_year or invalid_month:
        raise ValidationError(
            f"missing or unparseable values: Year={invalid_year}, Month={invalid_month}",
            reason="malformed year/month",
        )

    years = df["Year"].unique().sort().to_list()
    months = df["Month"].unique().sort().to_list()

    if len(months) != 1:
        raise ValidationError(
            f"inconsistent months: Month={sorted(months)}",
            reason="inconsistent months",
        )

    if len(years) != 1:
        raise ValidationError(
            f"inconsistent years: Year={sorted(years)}",
            reason="inconsistent years",
        )

    year = years[0]
    month = months[0]

    if not 1 <= month <= 12:
        raise ValidationError(f"invalid month: Month={month}", reason="invalid month")

    if not _MIN_YEAR <= year <= date.today().year:
        raise ValidationError(f"invalid year: Year={year}", reason="invalid year")

    return date(year, month, 1)
