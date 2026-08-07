import logging

from src.common.logging import get_logger


def test_logger_creation():
    logger = get_logger("test")

    assert isinstance(logger, logging.Logger)
    assert logger.name == "test"