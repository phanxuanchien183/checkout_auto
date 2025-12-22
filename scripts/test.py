"""
Script test để chạy thử checkout một lần (không cần đợi scheduler)
"""
import logging
import sys
from pathlib import Path

# Thêm src vào path để import được
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings
from src.hiwork_client import HiworkClient

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("test_checkout")


def main():
    logger.info("=" * 60)
    logger.info("Bắt đầu test checkout...")
    logger.info("=" * 60)

    client = HiworkClient()
    result = client.run_once()

    logger.info("=" * 60)
    logger.info("Kết quả:")
    logger.info("=" * 60)
    
    if result.get("ok"):
        logger.info("✅ THÀNH CÔNG!")
        logger.info(f"Step: {result.get('step')}")
        if "status_code" in result:
            logger.info(f"HTTP Status: {result['status_code']}")
        if "response" in result:
            logger.info(f"Response: {result['response']}")
    else:
        logger.error("❌ THẤT BẠI!")
        logger.error(f"Step: {result.get('step')}")
        logger.error(f"Error: {result.get('error', 'Unknown error')}")

    logger.info("=" * 60)
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())

