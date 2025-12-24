"""
Hiwork Client - Main class quản lý session và compose các components
"""
import requests
from typing import Dict, Any, Tuple

from ..config import settings
from . import auth, user, geocode, attendance, utils


class HiworkClient:
    """
    Client chính để tương tác với Hiwork API.
    
    Class này quản lý session và cung cấp interface để gọi các chức năng:
    - Authentication (login)
    - User info
    - Geocoding
    - Attendance (checkin/checkout)
    """

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "Connection": "keep-alive",
                "User-Agent": "Mozilla/5.0 (Linux; Android 14; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Mobile Safari/537.36",
                # App headers giả lập iOS (giữ giống curl bạn hay dùng)
                "X-Requested-With": settings.app_x_requested_with,
                "app_name": settings.app_name,
                "app_os_name": settings.app_os_name,
                "app_os_type": settings.app_os_type,
                "app_os_version": settings.app_os_version,
            }
        )

        # Cookie string từ .env (copy nguyên chuỗi "a=b; c=d; ...")
        if settings.hiwork_cookie:
            self.session.headers["Cookie"] = settings.hiwork_cookie

    # ========== Utils ==========
    @staticmethod
    def generate_random_coordinates(
        base_lat: float, base_long: float, radius_meters: float = 30.0
    ) -> Tuple[str, str]:
        """Tạo tọa độ ngẫu nhiên trong bán kính."""
        return utils.generate_random_coordinates(base_lat, base_long, radius_meters)

    def fetch_security_nonce(self) -> str:
        """Lấy security-nonce từ trang home."""
        return utils.fetch_security_nonce(self.session)

    # ========== Authentication ==========
    def fetch_login_nonce(self) -> str:
        """Lấy security-nonce từ trang login."""
        return auth.fetch_login_nonce(self.session)

    def login(self, email: str = None, password: str = None) -> Dict[str, Any]:
        """Đăng nhập vào Hiwork và lấy cookies."""
        return auth.login(self.session, email, password)

    # ========== User Info ==========
    def fetch_user_info(self) -> Dict[str, Any]:
        """Lấy thông tin user từ trang home."""
        return user.fetch_user_info(self.session)

    # ========== Geocoding ==========
    def reverse_geocode(self, lat: float, long: float, nonce: str = None) -> Dict[str, Any]:
        """Lấy tên địa chỉ từ tọa độ GPS."""
        return geocode.reverse_geocode(self.session, lat, long, nonce)

    # ========== Attendance ==========
    def checkout(self, nonce: str) -> requests.Response:
        """Gửi request checkout."""
        return attendance.checkout(self.session, nonce)

    def checkin(self, nonce: str) -> requests.Response:
        """Gửi request checkin."""
        return attendance.checkin(self.session, nonce)

    def run_checkout(self) -> Dict[str, Any]:
        """Chạy checkout một lần (fetch nonce + checkout)."""
        return attendance.run_checkout(self.session)

    def run_checkin(self) -> Dict[str, Any]:
        """Chạy checkin một lần (fetch nonce + checkin)."""
        return attendance.run_checkin(self.session)

    def run_once(self) -> Dict[str, Any]:
        """
        Chạy checkout một lần (alias cho run_checkout để tương thích ngược).

        Returns:
            Dict với kết quả checkout
        """
        return self.run_checkout()

