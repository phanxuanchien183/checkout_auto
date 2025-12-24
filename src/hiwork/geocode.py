"""
Geocoding component cho Hiwork Client
"""
import json
import requests
from typing import Dict, Any

from ..config import settings
from .utils import fetch_security_nonce


def reverse_geocode(session: requests.Session, lat: float, long: float, nonce: str = None) -> Dict[str, Any]:
    """
    Lấy tên địa chỉ (reverse geocode) từ tọa độ GPS.

    Args:
        session: Requests session
        lat: Vĩ độ (latitude)
        long: Kinh độ (longitude)
        nonce: Security nonce (nếu không truyền sẽ tự động lấy)

    Returns:
        Dict chứa kết quả:
        {
            "ok": True/False,
            "display_name": "Địa chỉ đầy đủ",
            "lat": lat,
            "long": long,
        }
    """
    # Lấy nonce nếu chưa có
    if not nonce:
        nonce = fetch_security_nonce(session)
        if not nonce:
            return {
                "ok": False,
                "error": "Không thể lấy security-nonce",
            }

    # Headers
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "en",
        "Connection": "keep-alive",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://hiwork.biz",
        "Referer": "https://hiwork.biz/user/share-location/?type=checkout&time_id=74&required=8&appt=N",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        "X-Requested-With": "XMLHttpRequest",
    }

    # Data
    data = {
        "action": "pv_reverse_geocode",
        "location_lat": str(lat),
        "location_long": str(long),
        "security-nonce": nonce,
    }

    try:
        r = session.post(
            settings.checkout_url,
            data=data,
            headers=headers,
            timeout=30,
            verify=False,
        )

        r.raise_for_status()

        # Parse response - xử lý các trường hợp đặc biệt
        response_text = r.text.strip()

        # Kiểm tra Content-Type header
        content_type = r.headers.get("Content-Type", "").lower()

        try:
            # Thử parse JSON trực tiếp
            response_data = r.json()
        except (ValueError, requests.exceptions.JSONDecodeError) as e:
            # Nếu không parse được, thử strip và parse lại
            try:
                # Có thể response có whitespace hoặc text thêm
                response_data = json.loads(response_text)
            except (ValueError, json.JSONDecodeError) as json_err:
                # Nếu vẫn không được, trả về toàn bộ response text
                if "<html" in response_text.lower() or "<!doctype" in response_text.lower():
                    return {
                        "ok": False,
                        "error": "Server trả về HTML thay vì JSON. Có thể cookie hết hạn hoặc lỗi server.",
                        "raw_response": response_text,  # Trả về toàn bộ response
                        "status_code": r.status_code,
                        "content_type": content_type,
                    }
                else:
                    return {
                        "ok": False,
                        "error": f"Response không phải JSON hợp lệ. JSONDecodeError: {str(json_err)}",
                        "raw_response": response_text,  # Trả về toàn bộ response
                        "status_code": r.status_code,
                        "content_type": content_type,
                    }

        # Kiểm tra có display_name không
        display_name = response_data.get("display_name", "")

        # Response có thể chỉ có display_name, đó là bình thường
        if display_name:
            return {
                "ok": True,
                "display_name": display_name,
                "lat": lat,
                "long": long,
                "response": response_data,
            }
        else:
            # Nếu không có display_name, kiểm tra xem response có gì
            return {
                "ok": False,
                "error": "Response không có display_name",
                "response": response_data,
                "status_code": r.status_code,
            }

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

