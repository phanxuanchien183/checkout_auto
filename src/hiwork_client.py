import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, Tuple
import urllib3
import random
import math

from .config import settings
from .utils import extract_security_nonce

# Tắt cảnh báo SSL cho môi trường dev/test (có thể có self-signed cert)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class HiworkClient:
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

    @staticmethod
    def generate_random_coordinates(
        base_lat: float, base_long: float, radius_meters: float = 30.0
    ) -> Tuple[str, str]:
        """
        Tạo tọa độ ngẫu nhiên trong bán kính radius_meters từ điểm gốc (base_lat, base_long).

        Args:
            base_lat: Vĩ độ gốc
            base_long: Kinh độ gốc
            radius_meters: Bán kính tính bằng mét (mặc định 30m)

        Returns:
            Tuple[str, str]: (lat, long) dưới dạng string với độ chính xác đủ
        """
        # Chuyển đổi mét sang độ
        # 1 độ vĩ độ ≈ 111,000 mét
        # 1 độ kinh độ ≈ 111,000 * cos(vĩ độ) mét
        lat_rad = math.radians(base_lat)
        meters_per_degree_lat = 111000.0
        meters_per_degree_long = 111000.0 * math.cos(lat_rad)

        # Tạo góc ngẫu nhiên (0 đến 2π) và khoảng cách ngẫu nhiên (0 đến radius)
        # Sử dụng căn bậc hai để phân bố đều trong hình tròn (không tập trung ở tâm)
        angle = random.uniform(0, 2 * math.pi)
        distance = math.sqrt(random.uniform(0, radius_meters ** 2))

        # Tính toán offset
        lat_offset = (distance * math.cos(angle)) / meters_per_degree_lat
        long_offset = (distance * math.sin(angle)) / meters_per_degree_long

        # Tọa độ mới
        new_lat = base_lat + lat_offset
        new_long = base_long + long_offset

        # Format với độ chính xác đủ (giữ nguyên format như ban đầu)
        return (f"{new_lat:.15f}", f"{new_long:.15f}")

    def fetch_security_nonce(self) -> str:
        r = self.session.get(settings.hiwork_home_url, timeout=30, verify=False)
        r.raise_for_status()

        # Cách 1: regex (nhanh)
        nonce = extract_security_nonce(r.text)
        if nonce:
            return nonce

        # Cách 2: parse HTML (phòng khi markup đổi)
        soup = BeautifulSoup(r.text, "html.parser")
        el = soup.select_one('input#security-nonce[name="security-nonce"]')
        return (el.get("value") or "").strip() if el else ""

    def checkout(self, nonce: str) -> requests.Response:
        """
        Gửi request checkout giống curl bạn cung cấp.

        curl gốc:
        - URL: https://hiwork.biz/wp-admin/admin-ajax.php
        - Phương thức: POST (multipart/form-data)
        - Các field: current_location, start_time, end_time, checkin_lat, checkin_long,
                     working_time_id, required, action, security-nonce, _wp_http_referer
        """
        # Header chung đã được set trong __init__ (Accept, X-Requested-With, Cookie, ...)
        # Ở đây chỉ bổ sung Origin / Referer để giống curl nhất có thể.
        extra_headers = {
            "Origin": "https://hiwork.biz",
            "Referer": "https://hiwork.biz/user/share-location/",
        }

        # Tọa độ gốc (điểm cố định)
        base_lat = 10.780584561115997
        base_long = 106.72240513265004

        # Tạo tọa độ ngẫu nhiên trong bán kính 30m từ điểm gốc
        checkin_lat, checkin_long = self.generate_random_coordinates(
            base_lat, base_long, radius_meters=30.0
        )

        data = {
            "current_location": "Đường D3, Khu phố 39, Phường An Khánh, Thủ Đức, Thành phố Hồ Chí Minh, 71108, Việt Nam",
            "start_time": "09:00",
            "end_time": "18:00",
            "checkin_lat": checkin_lat,
            "checkin_long": checkin_long,
            "working_time_id": "74",
            "required": "8",
            "action": "user_checkout_gps",
            "security-nonce": nonce,
            "_wp_http_referer": "/user/share-location/?type=checkout&time_id=74&required=8&appt=N",
        }

        r = self.session.post(
            settings.checkout_url,
            data=data,
            headers=extra_headers,
            timeout=30,
            verify=False,
        )
        r.raise_for_status()
        return r

    def run_once(self) -> Dict[str, Any]:
        nonce = self.fetch_security_nonce()
        if not nonce:
            return {
                "ok": False,
                "step": "fetch_nonce",
                "error": "Không tìm thấy security-nonce. Cookie hết hạn hoặc trang đổi cấu trúc.",
            }

        try:
            resp = self.checkout(nonce)
        except requests.HTTPError as e:
            return {
                "ok": False,
                "step": "checkout",
                "error": f"HTTPError: {e}",
                "status_code": getattr(e.response, "status_code", None),
                "body": getattr(e.response, "text", None),
            }
        except Exception as e:  # pragma: no cover - phòng lỗi bất ngờ
            return {
                "ok": False,
                "step": "checkout",
                "error": str(e),
            }

        # Hiwork thường trả JSON, nhưng để an toàn thì try/except
        try:
            data = resp.json()
        except ValueError:
            data = resp.text

        return {
            "ok": True,
            "step": "checkout",
            "status_code": resp.status_code,
            "response": data,
        }


