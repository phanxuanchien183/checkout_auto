"""
Script test để lấy thông tin user từ trang home
"""
import logging
import sys
import json
from pathlib import Path

# Thêm src vào path để import được
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings
from src.hiwork import HiworkClient

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("test_user_info")


def main():
    logger.info("=" * 60)
    logger.info("Bắt đầu test lấy thông tin user...")
    logger.info("=" * 60)

    client = HiworkClient()
    result = client.fetch_user_info()

    logger.info("=" * 60)
    logger.info("Kết quả:")
    logger.info("=" * 60)

    if result.get("ok"):
        logger.info("✅ THÀNH CÔNG!")
        logger.info("")
        
        # Thông tin user
        if "user_name" in result:
            logger.info(f"👤 Tên User: {result.get('user_name')}")
        if "avatar_url" in result:
            logger.info(f"🖼️  Avatar URL: {result.get('avatar_url')}")
        
        logger.info("")
        
        # Trạng thái checkin/checkout
        if "status" in result:
            status_emoji = "✅" if result["status"] == "checked_in" else "❌"
            logger.info(f"{status_emoji} Trạng thái: {result.get('status_text')}")
            logger.info(f"🎯 Hành động tiếp theo: {result.get('next_action')}")
            
            if "checkin_button_text" in result:
                logger.info(f"   - Text nút checkin: '{result.get('checkin_button_text')}'")
            if "checkout_button_text" in result:
                logger.info(f"   - Text nút checkout: '{result.get('checkout_button_text')}'")
        
        logger.info("")
        logger.info(f"🔐 Security Nonce: {result.get('security_nonce')}")
        logger.info(f"📄 HTML Length: {result.get('html_length')} bytes")
        logger.info(f"📡 Status Code: {result.get('status_code')}")
        
        # In toàn bộ kết quả dạng JSON đẹp
        logger.info("")
        logger.info("=" * 60)
        logger.info("Full Result (JSON):")
        logger.info("=" * 60)
        logger.info(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        logger.error("❌ THẤT BẠI!")
        logger.error(f"Error: {result.get('error', 'Unknown error')}")

    logger.info("=" * 60)
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())

