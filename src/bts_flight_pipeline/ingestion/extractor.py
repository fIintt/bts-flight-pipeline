from pathlib import Path

import polars as pl


def extract_csv(path: Path) -> pl.LazyFrame:
    lf = pl.scan_csv(path, infer_schema=False)

    # Drop the unnamed column created by the trailing comma in the source file
    valid_columns = [col for col in lf.collect_schema().names() if col]

    return (
        lf.select(valid_columns)
        .with_row_index("_source_row", offset=1)
        .with_columns(pl.col("_source_row").cast(pl.Int64))
    )
