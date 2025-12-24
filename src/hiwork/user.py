"""
User info component cho Hiwork Client
"""
import requests
from typing import Dict, Any
from bs4 import BeautifulSoup

from ..config import settings
from ..utils import extract_security_nonce


def fetch_user_info(session: requests.Session) -> Dict[str, Any]:
    """
    Lấy thông tin user từ trang home với headers đầy đủ giả lập iOS app.

    Args:
        session: Requests session

    Returns:
        Dict chứa thông tin user và security-nonce
    """
    # Headers giả lập app iOS (từ curl bạn cung cấp)
    ios_headers = {
        "Host": "hiwork.biz",
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 12_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/12.2 Mobile/15E148 Safari/604.1 [APP_NAME@!@STYLE-VOOK,APP_OS_NAME@!@ios,APP_OS_TYPE@!@I,APP_VERSION_CODE@!@1,APP_VERSION_NAME@!@1.0.0,APP_OS_VERSION@!@26.1,APP_PUSH_TOKEN@!@cNfV7DMCJUf5um1pdZK2L-:APA91bFSekE1_IqQuV5O-ZQF5sZyiLHmKm6Hi6f_SN30yen5KPHPV33kwjuLxJjcx7uAtOo6zuXFMvbONjCFXwATBb3EL0nRAVkst8CCuB7wM8le-16vrNc,APP_DEVICE_ID@!@7D0F350D-F2B1-4B22-89C7-AE166E6BC0BA,APP_DEVICE_MODEL@!@iPhone,app_language@!@vi,APP_COUNTRY_CODE@!@VN,APP_TIMEZONE@!@Asia/Ho_Chi_Minh,APP_LATITUDE@!@undefined,APP_LONGITUDE@!@undefined,USER_TOKEN@!@1421,STORE_ID@!@0,]",
        "USER_TOKEN": "1421",
        "APP_NAME": "STYLE-VOOK",
        "STORE_ID": "0",
        "APP_OS_NAME": "ios",
        "APP_OS_VERSION": "26.1",
        "APP_TIMEZONE": "Asia/Ho_Chi_Minh",
        "APP_VERSION_NAME": "1.0.0",
        "APP_DEVICE_ID": "7D0F350D-F2B1-4B22-89C7-AE166E6BC0BA",
        "APP_LATITUDE": "undefined",
        "APP_LONGITUDE": "undefined",
        "Accept-Language": "vi-VN,vi;q=0.9",
        "app_language": "vi",
        "APP_COUNTRY_CODE": "VN",
        "APP_VERSION_CODE": "1",
        "APP_DEVICE_MODEL": "iPhone",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "APP_OS_TYPE": "I",
        "APP_PUSH_TOKEN": "cNfV7DMCJUf5um1pdZK2L-:APA91bFSekE1_IqQuV5O-ZQF5sZyiLHmKm6Hi6f_SN30yen5KPHPV33kwjuLxJjcx7uAtOo6zuXFMvbONjCFXwATBb3EL0nRAVkst8CCuB7wM8le-16vrNc",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Site": "none",
    }

    try:
        r = session.get(
            settings.hiwork_home_url,
            headers=ios_headers,
            timeout=30,
            verify=False,
        )
        r.raise_for_status()

        # Parse HTML để lấy thông tin
        soup = BeautifulSoup(r.text, "html.parser")

        # Lấy security-nonce
        nonce = extract_security_nonce(r.text)
        if not nonce:
            nonce_el = soup.select_one('input#security-nonce[name="security-nonce"]')
            nonce = (nonce_el.get("value") or "").strip() if nonce_el else ""

        # Khởi tạo kết quả
        result = {
            "ok": True,
            "security_nonce": nonce,
            "html_length": len(r.text),
            "status_code": r.status_code,
        }

        # 1. Lấy tên user từ class "left align-items-center" → thẻ h3
        user_section = soup.select_one('.left.align-items-center')
        if user_section:
            user_name_el = user_section.find('h3')
            if user_name_el:
                result["user_name"] = user_name_el.get_text(strip=True)

            # Lấy avatar nếu có
            avatar_el = user_section.find('img', class_='avatar')
            if avatar_el and avatar_el.get('src'):
                result["avatar_url"] = avatar_el.get('src')

        # 2. Lấy trạng thái checkin/checkout
        # Tìm div có class "slide-button__container home-action..."
        slide_container = soup.select_one('.slide-button__container.home-action')
        if slide_container:
            # Kiểm tra có class "right" không
            has_right_class = 'right' in slide_container.get('class', [])

            # Lấy text từ các span
            checkin_text_el = slide_container.select_one('.slide-button__text.slide-text')
            checkout_text_el = slide_container.select_one('.slide-button__completed-overlay.slide-text')

            checkin_text = checkin_text_el.get_text(strip=True) if checkin_text_el else ""
            checkout_text = checkout_text_el.get_text(strip=True) if checkout_text_el else ""

            # Xác định trạng thái
            if has_right_class or "checkout" in checkout_text.lower():
                result["status"] = "checked_in"
                result["status_text"] = "Đã checkin, có thể checkout"
                result["next_action"] = "checkout"
            else:
                result["status"] = "checked_out"
                result["status_text"] = "Chưa checkin, cần checkin"
                result["next_action"] = "checkin"

            # Thêm text gốc để debug
            result["checkin_button_text"] = checkin_text
            result["checkout_button_text"] = checkout_text

        return result

    except requests.HTTPError as e:
        return {
            "ok": False,
            "error": f"HTTPError: {e}",
            "status_code": getattr(e.response, "status_code", None),
        }
    except Exception as e:
        return {
            "ok": False,
            "error": str(e),
        }

