"""
Script test các trường hợp login khác nhau
"""
import logging
import sys
from pathlib import Path

# Thêm src vào path để import được
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings
from src.hiwork import HiworkClient

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("test_login_cases")


def test_case(name: str, email=None, password=None):
    """Test một trường hợp login"""
    logger.info("")
    logger.info("=" * 80)
    logger.info(f"TEST CASE: {name}")
    logger.info("=" * 80)
    
    if email is None and password is None:
        logger.info("📧 Email: None (không truyền)")
        logger.info("🔑 Password: None (không truyền)")
    else:
        logger.info(f"📧 Email: {email}")
        logger.info(f"🔑 Password: {'*' * len(password) if password else '(trống)'}")
    
    client = HiworkClient()
    result = client.login(email=email, password=password)
    
    if result.get("ok"):
        logger.info("✅ Kết quả: OK")
        if result.get("login_success"):
            logger.info("🎉 Login thành công!")
        else:
            logger.info(f"⚠️  Login thất bại: {result.get('message')}")
    else:
        logger.info("❌ Kết quả: FAILED")
        logger.info(f"💬 Error: {result.get('error')}")
    
    return result


def main():
    logger.info("=" * 80)
    logger.info("TEST CÁC TRƯỜNG HỢP LOGIN")
    logger.info("=" * 80)

    # Test case 1: Không truyền gì → KHÔNG cho đăng nhập
    test_case(
        "1. Không truyền gì (email=None, password=None)",
        email=None,
        password=None
    )

    # Test case 2: email="abc@123", password=None → dùng settings
    test_case(
        "2. email='abc@123', password=None (dùng settings)",
        email="abc@123",
        password=None
    )

    # Test case 3: email="abc@123", password="" → dùng settings
    test_case(
        "3. email='abc@123', password='' (dùng settings)",
        email="abc@123",
        password=""
    )

    # Test case 4: email="abc@123", password="something" → ERROR
    test_case(
        "4. email='abc@123', password='something' (ERROR - không được truyền password)",
        email="abc@123",
        password="something"
    )

    # Test case 5: email hợp lệ, password có → OK
    if settings.hiwork_email:
        test_case(
            "5. email hợp lệ, password có (OK)",
            email=settings.hiwork_email,
            password=settings.hiwork_password
        )
    else:
        logger.info("")
        logger.info("⚠️  Test case 5 bỏ qua vì chưa có HIWORK_EMAIL trong .env")

    # Test case 6: email hợp lệ, password trống → ERROR
    test_case(
        "6. email hợp lệ, password='' (ERROR - password không được trống)",
        email="test@example.com",
        password=""
    )

    # Test case 7: email không hợp lệ, password có → ERROR
    test_case(
        "7. email không hợp lệ, password có (ERROR - email sai format)",
        email="not-an-email",
        password="password123"
    )

    # Test case 8: email trống, password có → ERROR
    test_case(
        "8. email='', password có (ERROR - email không được trống)",
        email="",
        password="password123"
    )

    logger.info("")
    logger.info("=" * 80)
    logger.info("KẾT THÚC TEST")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()

