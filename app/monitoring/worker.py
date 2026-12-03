import asyncio
import logging
import os

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "60"))


async def run_worker():
    logger.info("Monitoring worker started")

    while True:
        logger.info("Monitoring cycle")
        await asyncio.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    asyncio.run(run_worker())