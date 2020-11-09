import logging
import logging.handlers
from config.env import env_config
from config.env import path_config
from os import path


def configure_logger() -> logging.Logger:

    # Get logger and set level
    logger = logging.getLogger()
    logging_level = logging.INFO

    # Define formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Set level based on python environment level
    if env_config.production:
        logging_level = logging.INFO

    elif env_config.development:
        logging_level = logging.DEBUG

    # Get logs dir from config
    logs_dir: str = path_config.logs
    agents_info_log: str = path.join(logs_dir, "agents-info.log")
    agents_debug_log: str = path.join(logs_dir, "agents-debug.log")

    # Info rotating logs
    info_file_handler = logging.handlers.TimedRotatingFileHandler(
        agents_info_log, when="midnight", interval=1, backupCount=10
    )
    info_file_handler.setLevel(logging.INFO)
    info_file_handler.setFormatter(formatter)
    logger.addHandler(info_file_handler)

    # Debug rotating logs
    debug_file_handler = logging.handlers.TimedRotatingFileHandler(
        agents_debug_log, when="midnight", interval=1, backupCount=10
    )
    debug_file_handler.setLevel(logging.DEBUG)
    debug_file_handler.setFormatter(formatter)
    logger.addHandler(debug_file_handler)

    # Define handler for console logging
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.setLevel(logging_level)

    return logger