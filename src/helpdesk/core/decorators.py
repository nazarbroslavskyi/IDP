import functools
import logging
import time
from collections.abc import Callable


def log_duration[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    """Log how long each call of ``func`` takes (DEBUG level, the function's module logger).

    ``**P`` (ParamSpec) keeps the exact signature of the wrapped function, so pyright
    and the IDE still see its real parameters and return type.
    """
    logger = logging.getLogger(func.__module__)

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        started = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000
            logger.debug("%s took %.1f ms", func.__qualname__, elapsed_ms)

    return wrapper
