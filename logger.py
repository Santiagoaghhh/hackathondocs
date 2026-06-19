import logging

try:
    from rich.logging import RichHandler
    handlers = [RichHandler(rich_tracebacks=True, markup=True)]
except Exception:
    handlers = [logging.StreamHandler()]

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=handlers,
)

logger = logging.getLogger("metroeye")
