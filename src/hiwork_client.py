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

    def _send_attendance_request(
        self, nonce: str, action: str, referer_type: str
    ) -> requests.Response:
        """
        Gửi request checkin/checkout chung.

        Args:
            nonce: Security nonce từ trang home
            action: "user_checkin_gps" hoặc "user_checkout_gps"
            referer_type: "checkin" hoặc "checkout"

        Returns:
            requests.Response: Response từ server
        """
        # Header chung đã được set trong __init__ (Accept, X-Requested-With, Cookie, ...)
        # Ở đây chỉ bổ sung Origin / Referer để giống curl nhất có thể.
        extra_headers = {
            "Origin": "https://hiwork.biz",
            "Referer": "https://hiwork.biz/user/share-location/",
        }

        # Tạo tọa độ ngẫu nhiên trong bán kính từ điểm gốc
        checkin_lat, checkin_long = self.generate_random_coordinates(
            settings.base_lat,
            settings.base_long,
            radius_meters=settings.location_radius_meters,
        )

        # Tạo referer URL
        referer = f"/user/share-location/?type={referer_type}&time_id={settings.working_time_id}&required={settings.required}&appt=N"

        data = {
            "current_location": settings.current_location,
            "start_time": settings.start_time,
            "end_time": settings.end_time,
            "checkin_lat": checkin_lat,
            "checkin_long": checkin_long,
            "working_time_id": settings.working_time_id,
            "required": settings.required,
            "action": action,
            "security-nonce": nonce,
            "_wp_http_referer": referer,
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

    def checkout(self, nonce: str) -> requests.Response:
        """
        Gửi request checkout.

        Args:
            nonce: Security nonce từ trang home

        Returns:
            requests.Response: Response từ server
        """
        return self._send_attendance_request(
            nonce, "user_checkout_gps", "checkout"
        )

    def checkin(self, nonce: str) -> requests.Response:
        """
        Gửi request checkin.

        Args:
            nonce: Security nonce từ trang home

        Returns:
            requests.Response: Response từ server
        """
        return self._send_attendance_request(nonce, "user_checkin_gps", "checkin")

    def _parse_response(
        self, resp: requests.Response, step: str
    ) -> Dict[str, Any]:
        """
        Parse và validate response từ checkin/checkout.

        Args:
            resp: Response từ server
            step: "checkin" hoặc "checkout"

        Returns:
            Dict với kết quả đã được parse và validate
        """
        try:
            data = resp.json()
            # Kiểm tra response có success: true không
            is_success = isinstance(data, dict) and data.get("success") is True
            if is_success:
                company_id = data.get("company_id", "N/A")
                return {
                    "ok": True,
                    "step": step,
                    "status_code": resp.status_code,
                    "response": data,
                    "company_id": company_id,
                }
            else:
                # Response không có success: true
                return {
                    "ok": False,
                    "step": step,
                    "status_code": resp.status_code,
                    "response": data,
                    "error": "Response không có success: true",
                }
        except ValueError:
            # Response không phải JSON
            return {
                "ok": False,
                "step": step,
                "status_code": resp.status_code,
                "response": resp.text,
                "error": "Response không phải JSON",
            }

    def run_checkout(self) -> Dict[str, Any]:
        """
        Chạy checkout một lần (fetch nonce + checkout).

        Returns:
            Dict với kết quả checkout
        """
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
        except Exception as e:
            return {
                "ok": False,
                "step": "checkout",
                "error": str(e),
            }

        return self._parse_response(resp, "checkout")

    def run_checkin(self) -> Dict[str, Any]:
        """
        Chạy checkin một lần (fetch nonce + checkin).

        Returns:
            Dict với kết quả checkin
        """
        nonce = self.fetch_security_nonce()
        if not nonce:
            return {
                "ok": False,
                "step": "fetch_nonce",
                "error": "Không tìm thấy security-nonce. Cookie hết hạn hoặc trang đổi cấu trúc.",
            }

        try:
            resp = self.checkin(nonce)
        except requests.HTTPError as e:
            return {
                "ok": False,
                "step": "checkin",
                "error": f"HTTPError: {e}",
                "status_code": getattr(e.response, "status_code", None),
                "body": getattr(e.response, "text", None),
            }
        except Exception as e:
            return {
                "ok": False,
                "step": "checkin",
                "error": str(e),
            }

        return self._parse_response(resp, "checkin")

    def run_once(self) -> Dict[str, Any]:
        """
        Chạy checkout một lần (alias cho run_checkout để tương thích ngược).

        Returns:
            Dict với kết quả checkout
        """
        return self.run_checkout()


