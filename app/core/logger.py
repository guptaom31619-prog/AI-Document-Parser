import json
import logging
import sys

from loguru import logger


def _json_sink(message) -> None:
    record = message.record
    log_entry = {
        "timestamp": record["time"].strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "level": record["level"].name,
        "message": record["message"],
        **record["extra"],
    }
    print(json.dumps(log_entry), file=sys.stdout, flush=True)


class _InterceptHandler(logging.Handler):
    """Routes standard library / uvicorn logs into Loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def setup_logging() -> None:
    logger.remove()

    logger.add(
        _json_sink,
        level="INFO",
        colorize=False,
        backtrace=False,
        diagnose=False,
        format="{message}",
    )

    # Intercept uvicorn and standard logging
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "fastapi"):
        log = logging.getLogger(name)
        log.handlers = [_InterceptHandler()]
        log.propagate = False
