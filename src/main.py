import logging

from .config import settings
from .scheduler import start_scheduler


def main():
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    start_scheduler()


if __name__ == "__main__":
    main()


