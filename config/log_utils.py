import logging
import os
import inspect
from typing import Optional, Dict
from logging.handlers import RotatingFileHandler
from .env_config import config

# Set default log level based on environment variable
DEFAULT_LOG_LEVEL = logging.DEBUG if config.DEBUG else logging.INFO

# Dictionary to store global loggers by name
_loggers: Dict[str, logging.Logger] = {}

def setup_logger(
    name: Optional[str] = None,
    log_file: Optional[str] = None,
    level: int = DEFAULT_LOG_LEVEL,
    to_console: bool = True
) -> logging.Logger:
    """
    Set up a logger with automatic module name detection, rotating file logging, and optional console logging.

    Args:
        name (Optional[str]): Logger name. If None, uses calling module name.
        log_file (Optional[str]): Log file name. If None, uses '{logger_name}.log'.
        level (int): Logging level. Defaults to logging.INFO.
        to_console (bool): Enable console logging. Defaults to True.

    Returns:
        logging.Logger: Configured logger instance.
    """
    # Detect module name if not provided
    if name is None:
        caller_frame = inspect.stack()[1]
        module = inspect.getmodule(caller_frame[0])
        if module and module.__name__ != "__main__":
            name = module.__name__
        else:
            # Fallback to filename (without .py extension)
            filename = os.path.basename(caller_frame.filename)
            name = os.path.splitext(filename)[0]
            
    # Return if already created
    if name in _loggers:
        return _loggers[name]

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

        # Logs directory
        log_dir = os.path.join(os.getcwd(), "autogen_logs/files")
        os.makedirs(log_dir, exist_ok=True)

        # Log file name
        file_name = log_file or f"{name.replace('.', '_')}.log"
        log_path = os.path.join(log_dir, file_name)

        # File handler with rotation
        file_handler = RotatingFileHandler(log_path, maxBytes=5 * 1024 * 1024, backupCount=3)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Optional console logging
        if to_console:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

    _loggers[name] = logger
    return logger

def get_logger(name: str) -> Optional[logging.Logger]:
    """
    Get an existing logger by name.

    Args:
        name (str): Logger name.

    Returns:
        Optional[logging.Logger]: Logger if exists, else None.
    """
    return _loggers.get(name)
