"""Retry utilities for idempotency and resilience."""

import functools
import hashlib
import json
from typing import Any, Callable

from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


def generate_idempotency_key(*args, **kwargs) -> str:
    """
    Generate idempotency key from function arguments.

    Args:
        *args: Positional arguments
        **kwargs: Keyword arguments

    Returns:
        Idempotency key (hash)
    """
    # Create deterministic string from arguments
    key_data = {
        "args": [str(arg) for arg in args],
        "kwargs": {k: str(v) for k, v in sorted(kwargs.items())},
    }
    key_string = json.dumps(key_data, sort_keys=True)

    # Generate hash
    return hashlib.sha256(key_string.encode()).hexdigest()


def idempotent(func: Callable) -> Callable:
    """
    Decorator to make functions idempotent using in-memory cache.

    For production, this should use Redis or similar distributed cache.

    Args:
        func: Function to wrap

    Returns:
        Wrapped function
    """
    cache: dict[str, Any] = {}

    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        # Generate idempotency key
        key = generate_idempotency_key(*args, **kwargs)

        # Check cache
        if key in cache:
            logger.info("idempotent_cache_hit", key=key[:16], function=func.__name__)
            return cache[key]

        # Execute function
        logger.info("idempotent_cache_miss", key=key[:16], function=func.__name__)
        result = await func(*args, **kwargs)

        # Store in cache
        cache[key] = result

        return result

    return wrapper

