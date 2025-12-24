"""
Utility functions cho Hiwork Client
"""
import random
import math
from typing import Tuple
from bs4 import BeautifulSoup
import requests

from ..config import settings
from ..utils import extract_security_nonce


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


def fetch_security_nonce(session: requests.Session) -> str:
    """
    Lấy security-nonce từ trang home.

    Args:
        session: Requests session

    Returns:
        Security nonce string hoặc chuỗi rỗng nếu không tìm thấy
    """
    r = session.get(settings.hiwork_home_url, timeout=30, verify=False)
    r.raise_for_status()

    # Cách 1: regex (nhanh)
    nonce = extract_security_nonce(r.text)
    if nonce:
        return nonce

    # Cách 2: parse HTML (phòng khi markup đổi)
    soup = BeautifulSoup(r.text, "html.parser")
    el = soup.select_one('input#security-nonce[name="security-nonce"]')
    return (el.get("value") or "").strip() if el else ""

