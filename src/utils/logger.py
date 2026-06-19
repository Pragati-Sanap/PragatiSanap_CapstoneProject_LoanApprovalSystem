"""
Logging configuration for the loan approval system.
Centralized logger setup for all modules.
"""

import logging
import os
from pathlib import Path

def get_logger(name: str) -> logging.Logger:
    """
    Create and configure a logger for a module.

    Args:
        name: Module name (__name__)

    Returns:
        Configured logger instance
    """
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logger = logging.getLogger(name)
    log_level = os.getenv("LOG_LEVEL", "INFO")
    logger.setLevel(getattr(logging, log_level))

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))

    # File handler
    file_handler = logging.FileHandler(log_dir / "loan_system.log")
    file_handler.setLevel(getattr(logging, log_level))

    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
