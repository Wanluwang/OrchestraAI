import structlog

from src.observability.logging import (
    configure_logging,
    get_logger,
)


def test_configure_logging():
    configure_logging()

    logger = get_logger("orchestraai")

    assert logger is not None


def test_get_logger():
    logger = get_logger("query_service")

    assert logger is not None


def test_json_logging_configuration():
    configure_logging(json_logs=True)

    logger = get_logger("inference")

    assert logger is not None