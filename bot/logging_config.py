"""
Centralized logging configuration for the trading bot.

Every API request, response, and error is logged to a rotating log file
so that the deliverable log files (one MARKET order, one LIMIT order) can
be produced simply by running the CLI.
"""

import logging
import os

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "trading_bot.log")


def get_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Returns a configured logger that writes to both the console and a
    log file. Safe to call multiple times (won't duplicate handlers).
    """
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger(name)

    if logger.handlers:
        # Logger already configured (e.g. imported in multiple modules)
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler - captures everything, this is what gets submitted
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler - keeps CLI output readable (INFO and above only)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
