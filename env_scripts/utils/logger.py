"""Logger setup."""
import logging
import sys
from functools import cache
from typing import Final, Optional

from .constants import LOGGER_DEBUG_ARG


def setup_logger(log_level: Optional[int] = None) -> logging.Logger:
    """Configure logging and return the root logger."""
    log_format: Final[str] = '[%(asctime)s][%(levelname)-8s][%(funcName)s:%(lineno)d] %(message)s'
    if log_level is None:
        log_level = logging.DEBUG if LOGGER_DEBUG_ARG in sys.argv else logging.INFO

    logging.basicConfig(format=log_format, datefmt='%H:%M:%S %d/%m/%Y', level=log_level)

    return logging.getLogger()


@cache
def get_logger() -> logging.Logger:
    """Get the root logger, setting up logging on the first call."""
    return setup_logger()
