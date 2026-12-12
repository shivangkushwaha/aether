
import logging
import logging.config

from colorlog import ColoredFormatter


def setup_logging(debug: bool = False) -> None:
    log_level = "DEBUG" if debug else "INFO"

    formatter = ColoredFormatter(
        "%(log_color)s%(asctime)s | %(levelname)-8s | "
        "%(name)s | %(message)s%(reset)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "bold_red",
        },
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Avoid duplicate console output after reinitialization.
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)

    logging.captureWarnings(True)
