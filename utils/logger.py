import logging
from typing import Optional

# Configure root logger only once for the whole app
logging.basicConfig(
    level=logging.INFO,  # Change to logging.DEBUG for more verbosity
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


def get_logger(name: Optional[str] = None):
    """Get a logger with the given name (or root if None)."""
    return logging.getLogger(name)
