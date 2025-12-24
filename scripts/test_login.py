"""
Script test để thử login và lấy cookies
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

logger = logging.getLogger("test_login")


def main():
    logger.info("=" * 80)
    logger.info("Bắt đầu test login...")
    logger.info("=" * 80)

    # Kiểm tra xem có email/password trong .env chưa
    if not settings.hiwork_email or not settings.hiwork_password:
        logger.error("❌ Chưa có HIWORK_EMAIL hoặc HIWORK_PASSWORD trong .env")
        logger.error("Vui lòng thêm vào file .env:")
        logger.error("  HIWORK_EMAIL=your_email@gmail.com")
        logger.error("  HIWORK_PASSWORD=your_password")
        return 1

    logger.info(f"📧 Email: {settings.hiwork_email}")
    logger.info(f"🔑 Password: {'*' * len(settings.hiwork_password)}")
    logger.info("")

    client = HiworkClient()
    result = client.login()

    logger.info("=" * 80)
    logger.info("Kết quả:")
    logger.info("=" * 80)

    if result.get("ok"):
        logger.info("✅ Request thành công!")
        logger.info(f"📡 Status Code: {result.get('status_code')}")
        logger.info("")

        # Kiểm tra login có thành công không
        if result.get("login_success"):
            logger.info("🎉 ĐĂNG NHẬP THÀNH CÔNG!")
            logger.info(f"💬 Message: {result.get('message')}")
        else:
            logger.warning("⚠️  Request OK nhưng login thất bại")
            logger.warning(f"💬 Message: {result.get('message')}")

        logger.info("")

        # Hiển thị cookies quan trọng
        important_cookies = result.get("important_cookies", {})
        if important_cookies:
            logger.info("🍪 Cookies quan trọng đã lấy được:")
            for key, value in important_cookies.items():
                # Hiển thị rút gọn cho cookie dài
                display_value = value if len(value) <= 50 else f"{value[:47]}..."
                logger.info(f"   - {key}: {display_value}")
        else:
            logger.warning("⚠️  Không tìm thấy cookies quan trọng!")

        logger.info("")

        # Hiển thị tất cả cookies
        all_cookies = result.get("cookies", {})
        logger.info(f"📦 Tổng số cookies: {len(all_cookies)}")
        
        logger.info("")
        logger.info("🔗 Cookie String (dùng cho HIWORK_COOKIE trong .env):")
        logger.info("=" * 80)
        cookie_string = result.get("cookie_string", "")
        # Chia thành nhiều dòng cho dễ đọc
        if len(cookie_string) > 100:
            logger.info(cookie_string[:100] + "...")
            logger.info("(Cookie string đầy đủ xem ở Full Result)")
        else:
            logger.info(cookie_string)

        logger.info("")
        logger.info("=" * 80)
        logger.info("Full Result (JSON):")
        logger.info("=" * 80)
        # Không in cookie_string trong JSON để tránh quá dài
        result_copy = result.copy()
        if "cookie_string" in result_copy and len(result_copy["cookie_string"]) > 200:
            result_copy["cookie_string"] = result_copy["cookie_string"][:200] + "... (truncated)"
        logger.info(json.dumps(result_copy, indent=2, ensure_ascii=False))

    else:
        logger.error("❌ THẤT BẠI!")
        logger.error(f"Error: {result.get('error', 'Unknown error')}")
        if "status_code" in result:
            logger.error(f"Status Code: {result['status_code']}")

    logger.info("=" * 80)
    return 0 if result.get("ok") and result.get("login_success") else 1


if __name__ == "__main__":
    sys.exit(main())

