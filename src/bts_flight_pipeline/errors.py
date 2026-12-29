import re
from collections.abc import Generator
from contextlib import contextmanager
from textwrap import shorten

import polars as pl
import psycopg


class PipelineError(Exception):
    reason = "pipeline error"  # default

    def __init__(self, message: str, *, reason: str | None = None):
        super().__init__(message)
        self.message = message

        if reason is not None:
            self.reason = reason


class ValidationError(PipelineError):
    reason = "validation failed"


class SchemaError(ValidationError):
    reason = "invalid schema"


class MalformedFileError(ValidationError):
    reason = "malformed file"


class LoadError(PipelineError):
    reason = "load failed"


def _truncate_error(err: Exception, limit: int = 100) -> str:
    text = str(err).strip().splitlines()[0] if str(err).strip() else type(err).__name__

    return shorten(text, limit, placeholder="...")


@contextmanager
def map_exceptions() -> Generator[None]:
    try:
        yield

    except PipelineError:
        raise

    except pl.exceptions.ColumnNotFoundError as err:
        match = re.search(r'unable to find column "([^"]+)"', str(err))
        column = match.group(1) if match else "unknown"

        raise SchemaError(f"missing column: {column}") from err

    except (pl.exceptions.ComputeError, pl.exceptions.NoDataError) as err:
        raise MalformedFileError(_truncate_error(err)) from err

    except psycopg.Error as err:
        raise LoadError(_truncate_error(err)) from err

    except Exception as err:
        raise PipelineError(_truncate_error(err)) from err
