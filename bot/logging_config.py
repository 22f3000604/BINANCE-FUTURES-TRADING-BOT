"""
Logging configuration for the trading bot.

Sets up dual logging destination:
  - File handler (DEBUG level): records full details of API interactions.
  - Console handler (INFO level): displays summary status updates in the terminal.
"""

import logging
import os
from datetime import datetime


def setup_logging(log_file: str | None = None) -> logging.Logger:
    """Configure and return the root logger for the trading bot.

    Args:
        log_file: Custom log filename. If None, a timestamped name is used.

    Returns:
        Configured logging.Logger instance.
    """
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)

    if log_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"trading_bot_{timestamp}.log"

    log_path = os.path.join(log_dir, log_file)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # Avoid duplicate handlers if setup is called multiple times
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File Handler - Captures detailed debug info
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console Handler - Displays key status updates
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.info(f"Logging initialized. Log file: {log_path}")

    return logger
