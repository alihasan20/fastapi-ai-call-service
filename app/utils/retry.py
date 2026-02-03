import asyncio
import logging

logger = logging.getLogger(__name__)

async def retry_with_backoff(func, *args, retries=5, base_delay=1):
    attempt = 0

    while attempt < retries:
        try:
            return await func(*args)
        except Exception as e:
            attempt += 1
            wait_time = base_delay * (2 ** attempt)

            logger.warning(
                f"Retry {attempt}/{retries} failed. "
                f"Retrying in {wait_time}s"
            )

            if attempt >= retries:
                raise

            await asyncio.sleep(wait_time)
