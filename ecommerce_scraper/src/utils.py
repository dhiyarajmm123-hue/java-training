"""
E-Commerce Product Data Extraction and Analysis
Utilities Module (src/utils.py)

This module defines custom error exceptions to handle exceptions across modules,
and initializes logging configuration to record script activity to log files and standard output.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import os
import logging

# =====================================================================
# CUSTOM EXCEPTIONS HIERARCHY
# =====================================================================

class ScraperException(Exception):
    """Base exception class for all errors in the scraping and analysis portal."""
    pass

class NetworkException(ScraperException):
    """Raised when HTTP network requests fail (e.g. timeout, connection error)."""
    pass

class ParserException(ScraperException):
    """Raised when HTML parsing fails or target tags are absent."""
    pass

class DatabaseException(ScraperException):
    """Raised when database query or persistence operations encounter issues."""
    pass

class ExporterException(ScraperException):
    """Raised when CSV or Excel file generation encounters storage/write issues."""
    pass

class AnalyzerException(ScraperException):
    """Raised when Pandas analysis or Matplotlib plotting experiences computation failures."""
    pass


# =====================================================================
# SYSTEM LOGGING CONFIGURATION
# =====================================================================

def setup_logger(log_file_path: str, log_level_str: str = "INFO") -> logging.Logger:
    """
    Initializes a custom application logger that outputs logs concurrently
    to the system console (stdout) and a rolling local log file.
    
    :param log_file_path: Path where the logs should be saved (e.g., data/scraper.log).
    :param log_level_str: Level of logging ('DEBUG', 'INFO', 'WARNING', 'ERROR').
    :return: An active logging.Logger instance.
    """
    # Parse log level string to logging module constant
    level = getattr(logging, log_level_str.upper(), logging.INFO)
    
    # Create output directory for logs if it does not exist
    log_dir = os.path.dirname(log_file_path)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
        
    # Get or create the root logger for our application namespace
    logger = logging.getLogger("ScraperApp")
    logger.setLevel(level)
    
    # Clear any pre-existing handlers to prevent duplicate logs
    if logger.hasHandlers():
        logger.handlers.clear()
        
    # Define a clean layout design for logging messages
    log_format = logging.Formatter(
        "[%(asctime)s] [%(levelname)-8s] [%(name)s] : %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # 1. Console Handler (for real-time stdout visibility)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(log_format)
    logger.addHandler(console_handler)
    
    # 2. File Handler (for persistent debugging history)
    try:
        file_handler = logging.FileHandler(log_file_path, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(log_format)
        logger.addHandler(file_handler)
    except IOError as e:
        logger.warning(f"Could not create file log handler at {log_file_path}: {e}. Logging to console only.")
        
    # Prevent logs from bubbling up to system default handlers (which duplicate output)
    logger.propagate = False
    
    return logger
