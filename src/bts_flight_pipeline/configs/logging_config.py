import logging

from rich.console import Console
from rich.highlighter import RegexHighlighter
from rich.logging import RichHandler
from rich.theme import Theme


class PipelineHighlighter(RegexHighlighter):
    base_style = "pipeline."
    highlights = (
        r"(?P<number>\b\d[\d,]*\b)",
        r"(?P<duration>\b\d+(?:\.\d+)?s\b)",
        r"(?P<load_id>\bload_id=\d+\b)",
    )


_LOGGING_THEME = Theme(
    {
        "pipeline.number": "yellow",
        "pipeline.duration": "bold cyan",
        "pipeline.load_id": "green",
    }
)


def configure_logging(level: int = logging.INFO) -> None:
    handler = RichHandler(
        console=Console(theme=_LOGGING_THEME),
        highlighter=PipelineHighlighter(),
        show_time=False,
        show_path=False,
        rich_tracebacks=True,
    )
    logging.basicConfig(
        level=level, format="%(name)s | %(message)s", handlers=[handler]
    )
