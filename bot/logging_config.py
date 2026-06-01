"""Logging configuration using loguru."""

import sys
from loguru import logger


def setup_logging(log_file: str = "trading_bot.log"):
    """
    Configure logging for the application.
    
    Args:
        log_file: Path to the log file
    """
    # Remove default handler
    logger.remove()
    
    # Add console handler with colorized output
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> | <level>{message}</level>",
        level="INFO",
        colorize=True
    )
    
    # Add file handler for detailed logging
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="gz"
    )
    
    return logger


# Global logger instance
app_logger = setup_logging()