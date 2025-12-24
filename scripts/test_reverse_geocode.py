"""
Script test để lấy địa chỉ từ tọa độ GPS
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

logger = logging.getLogger("test_reverse_geocode")


def main():
    logger.info("=" * 80)
    logger.info("Bắt đầu test reverse geocode (lấy địa chỉ từ tọa độ)...")
    logger.info("=" * 80)

    client = HiworkClient()

    # Test với tọa độ mặc định từ settings
    lat = settings.base_lat
    long = settings.base_long

    # logger.info(f"📍 Tọa độ:")
    # logger.info(f"   - Latitude: {lat}")
    # logger.info(f"   - Longitude: {long}")
    # logger.info("")

    # result = client.reverse_geocode(lat, long)

    # logger.info("=" * 80)
    # logger.info("Kết quả:")
    # logger.info("=" * 80)

    # if result.get("ok"):
    #     logger.info("✅ THÀNH CÔNG!")
    #     logger.info("")
    #     logger.info(f"🏠 Địa chỉ:")
    #     logger.info(f"   {result.get('display_name')}")
    #     logger.info("")
    #     logger.info(f"📍 Tọa độ đã dùng:")
    #     logger.info(f"   - Latitude: {result.get('lat')}")
    #     logger.info(f"   - Longitude: {result.get('long')}")
    # else:
    #     logger.error("❌ THẤT BẠI!")
    #     logger.error(f"Error: {result.get('error', 'Unknown error')}")
    #     if "status_code" in result:
    #         logger.error(f"Status Code: {result['status_code']}")

    # logger.info("")
    # logger.info("=" * 80)
    # logger.info("Full Result (JSON):")
    # logger.info("=" * 80)
    # logger.info(json.dumps(result, indent=2, ensure_ascii=False))

    logger.info("")
    logger.info("=" * 80)
    
    # Test với tọa độ ngẫu nhiên
    logger.info("")
    logger.info("Test với tọa độ ngẫu nhiên trong bán kính 30m:")
    logger.info("=" * 80)
    
    # checkin_lat, checkin_long = client.generate_random_coordinates(
    #     settings.base_lat,
    #     settings.base_long,
    #     radius_meters=settings.location_radius_meters,
    # )
    
    logger.info(f"📍 Tọa độ random:")
    logger.info(f"   - Latitude: {lat}")
    logger.info(f"   - Longitude: {long}")
    logger.info("")
    
    result2 = client.reverse_geocode(float(lat), float(long))
    
    logger.info("")
    logger.info("=" * 80)
    logger.info("Kết quả (tọa độ random):")
    logger.info("=" * 80)
    
    if result2.get("ok"):
        logger.info("✅ THÀNH CÔNG!")
        logger.info("")
        logger.info(f"🏠 Địa chỉ:")
        logger.info(f"   {result2.get('display_name')}")
        logger.info("")
        logger.info(f"📍 Tọa độ đã dùng:")
        logger.info(f"   - Latitude: {result2.get('lat')}")
        logger.info(f"   - Longitude: {result2.get('long')}")
    else:
        logger.error("❌ THẤT BẠI!")
        logger.error(f"Error: {result2.get('error', 'Unknown error')}")
        if "status_code" in result2:
            logger.error(f"Status Code: {result2['status_code']}")
        if "content_type" in result2:
            logger.error(f"Content-Type: {result2['content_type']}")
        if "raw_response" in result2:
            logger.info("")
            logger.info("Raw Response từ server (toàn bộ):")
            logger.info("=" * 80)
            raw = result2["raw_response"]
            logger.info(raw)
            logger.info("=" * 80)
            logger.info(f"Độ dài response: {len(raw)} ký tự")
        if "response" in result2:
            logger.info("")
            logger.info("Response đã parse:")
            logger.info(json.dumps(result2["response"], indent=2, ensure_ascii=False))

    logger.info("")
    logger.info("=" * 80)
    logger.info("Full Result 2 (JSON):")
    logger.info("=" * 80)
    logger.info(json.dumps(result2, indent=2, ensure_ascii=False))

    logger.info("=" * 80)
    return 0 if  result2.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())

