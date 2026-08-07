import logging

from .config import settings
from .scheduler import start_scheduler


def main():
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    logger = logging.getLogger("checkout_auto")
    if settings.enable_scheduler:
        start_scheduler()
    else:
        logger.info("Tính năng chạy script tự động lúc 18:00 hiện đang TẮT (ENABLE_SCHEDULER=false).")


if __name__ == "__main__":
    main()


