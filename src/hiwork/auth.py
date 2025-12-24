"""
Authentication component cho Hiwork Client
"""
import re
import requests
from typing import Dict, Any
from bs4 import BeautifulSoup

from ..config import settings
from ..utils import extract_security_nonce


def fetch_login_nonce(session: requests.Session) -> str:
    """
    Lấy security-nonce từ trang login.

    Args:
        session: Requests session

    Returns:
        Security nonce string hoặc chuỗi rỗng nếu không tìm thấy
    """
    login_url = "https://hiwork.biz/user/login/"

    try:
        r = session.get(login_url, timeout=30, verify=False)
        r.raise_for_status()

        # Cách 1: regex (nhanh)
        nonce = extract_security_nonce(r.text)
        if nonce:
            return nonce

        # Cách 2: parse HTML (phòng khi markup đổi)
        soup = BeautifulSoup(r.text, "html.parser")
        el = soup.select_one('input#security-nonce[name="security-nonce"]')
        return (el.get("value") or "").strip() if el else ""
    except Exception:
        return ""


def login(session: requests.Session, email: str = None, password: str = None) -> Dict[str, Any]:
    """
    Đăng nhập vào Hiwork và lấy cookies.

    Args:
        session: Requests session
        email: Email đăng nhập
               - Không truyền (None): KHÔNG cho đăng nhập
               - "abc@123": Dùng email/password mặc định từ settings (password có thể để trống)
               - Email hợp lệ: Phải đúng định dạng email, password không được trống
        password: Mật khẩu
               - Chỉ cần khi email="abc@123" (có thể để trống) hoặc email hợp lệ (bắt buộc)

    Returns:
        Dict chứa kết quả login và cookies
    """
    # Trường hợp 1: Không truyền gì → KHÔNG cho đăng nhập
    if email is None and password is None:
        return {
            "ok": False,
            "error": "Không được phép đăng nhập khi không truyền tham số.",
        }

    # Trường hợp 2: email="abc@123" và password rỗng/None → dùng settings
    if email == "abc@123":
        if password is None or password == "":
            # Dùng credentials mặc định từ settings
            email = settings.hiwork_email
            password = settings.hiwork_password

            if not email or not password:
                return {
                    "ok": False,
                    "error": "Email hoặc password không được cung cấp trong settings. Kiểm tra HIWORK_EMAIL và HIWORK_PASSWORD trong .env",
                }
        else:
            return {
                "ok": False,
                "error": "Khi dùng email='abc@123', password phải để trống hoặc None để dùng credentials mặc định.",
            }
    else:
        # Trường hợp 3: Email cụ thể → phải validate
        if email is None or email == "":
            return {
                "ok": False,
                "error": "Email không được để trống",
            }

        # Validate email format
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return {
                "ok": False,
                "error": f"Email không đúng định dạng: {email}",
            }

        # Password không được trống
        if password is None or password == "":
            return {
                "ok": False,
                "error": "Password không được để trống khi dùng email cụ thể.",
            }

    # Bước 1: Lấy nonce từ trang login
    nonce = fetch_login_nonce(session)
    if not nonce:
        return {
            "ok": False,
            "error": "Không thể lấy security-nonce từ trang login",
        }

    # Bước 2: Gửi request login
    login_url = "https://hiwork.biz/wp-admin/admin-ajax.php"

    # Headers giả lập iOS app
    headers = {
        "Host": "hiwork.biz",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "X-Requested-With": "XMLHttpRequest",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Dest": "empty",
        "Accept-Language": "vi-VN,vi;q=0.9",
        "Origin": "https://hiwork.biz",
        "Referer": "https://hiwork.biz/user/login/",
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 12_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/12.2 Mobile/15E148 Safari/604.1 [APP_NAME@!@STYLE-VOOK,APP_OS_NAME@!@ios,APP_OS_TYPE@!@I,APP_VERSION_CODE@!@1,APP_VERSION_NAME@!@1.0.0,APP_OS_VERSION@!@26.1,APP_PUSH_TOKEN@!@cNfV7DMCJUf5um1pdZK2L-:APA91bFSekE1_IqQuV5O-ZQF5sZyiLHmKm6Hi6f_SN30yen5KPHPV33kwjuLxJjcx7uAtOo6zuXFMvbONjCFXwATBb3EL0nRAVkst8CCuB7wM8le-16vrNc,APP_DEVICE_ID@!@7D0F350D-F2B1-4B22-89C7-AE166E6BC0BA,APP_DEVICE_MODEL@!@iPhone,app_language@!@vi,APP_COUNTRY_CODE@!@VN,APP_TIMEZONE@!@Asia/Ho_Chi_Minh,APP_LATITUDE@!@undefined,APP_LONGITUDE@!@undefined,USER_TOKEN@!@,STORE_ID@!@,]",
    }

    # Data gửi lên
    data = {
        "user_email": email,
        "user_password": password,
        "iagree": "1",
        "action": "team_login",
        "security-nonce": nonce,
        "_wp_http_referer": "/user/login/",
    }

    try:
        r = session.post(
            login_url,
            data=data,
            headers=headers,
            timeout=30,
            verify=False,
        )
        r.raise_for_status()

        # Parse response
        try:
            response_data = r.json()
        except ValueError:
            response_data = {"raw": r.text}

        # Lấy cookies từ session
        cookies = {}
        for cookie in session.cookies:
            cookies[cookie.name] = cookie.value

        # Kiểm tra các cookies quan trọng
        important_cookies = [
            "APP_LOGIN",
            "IS_LOGIN_BY_SN",
            "USER_ID",
            "wordpress_logged_in_86e62622839aa200e6eba909bcdda830",
        ]

        found_cookies = {k: v for k, v in cookies.items() if k in important_cookies}

        # Tạo cookie string để dùng cho các request sau
        cookie_string = "; ".join([f"{k}={v}" for k, v in cookies.items()])

        result = {
            "ok": True,
            "status_code": r.status_code,
            "response": response_data,
            "cookies": cookies,
            "important_cookies": found_cookies,
            "cookie_string": cookie_string,
        }

        # Kiểm tra xem login có thành công không
        if isinstance(response_data, dict):
            if response_data.get("success"):
                result["login_success"] = True
                result["message"] = "Đăng nhập thành công!"
            else:
                result["login_success"] = False
                result["message"] = response_data.get("message", "Đăng nhập thất bại")

        # Cập nhật cookie vào session headers
        if found_cookies:
            session.headers["Cookie"] = cookie_string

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

