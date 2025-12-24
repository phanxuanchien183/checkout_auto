"""
Attendance component cho Hiwork Client (checkin/checkout)
"""
import requests
from typing import Dict, Any

from ..config import settings
from .utils import generate_random_coordinates, fetch_security_nonce


def _send_attendance_request(
    session: requests.Session, nonce: str, action: str, referer_type: str
) -> requests.Response:
    """
    Gửi request checkin/checkout chung.

    Args:
        session: Requests session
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
    checkin_lat, checkin_long = generate_random_coordinates(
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

    r = session.post(
        settings.checkout_url,
        data=data,
        headers=extra_headers,
        timeout=30,
        verify=False,
    )
    r.raise_for_status()
    return r


def checkout(session: requests.Session, nonce: str) -> requests.Response:
    """
    Gửi request checkout.

    Args:
        session: Requests session
        nonce: Security nonce từ trang home

    Returns:
        requests.Response: Response từ server
    """
    return _send_attendance_request(session, nonce, "user_checkout_gps", "checkout")


def checkin(session: requests.Session, nonce: str) -> requests.Response:
    """
    Gửi request checkin.

    Args:
        session: Requests session
        nonce: Security nonce từ trang home

    Returns:
        requests.Response: Response từ server
    """
    return _send_attendance_request(session, nonce, "user_checkin_gps", "checkin")


def _parse_response(resp: requests.Response, step: str) -> Dict[str, Any]:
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


def run_checkout(session: requests.Session) -> Dict[str, Any]:
    """
    Chạy checkout một lần (fetch nonce + checkout).

    Args:
        session: Requests session

    Returns:
        Dict với kết quả checkout
    """
    nonce = fetch_security_nonce(session)
    if not nonce:
        return {
            "ok": False,
            "step": "fetch_nonce",
            "error": "Không tìm thấy security-nonce. Cookie hết hạn hoặc trang đổi cấu trúc.",
        }

    try:
        resp = checkout(session, nonce)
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

    return _parse_response(resp, "checkout")


def run_checkin(session: requests.Session) -> Dict[str, Any]:
    """
    Chạy checkin một lần (fetch nonce + checkin).

    Args:
        session: Requests session

    Returns:
        Dict với kết quả checkin
    """
    nonce = fetch_security_nonce(session)
    if not nonce:
        return {
            "ok": False,
            "step": "fetch_nonce",
            "error": "Không tìm thấy security-nonce. Cookie hết hạn hoặc trang đổi cấu trúc.",
        }

    try:
        resp = checkin(session, nonce)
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

    return _parse_response(resp, "checkin")

