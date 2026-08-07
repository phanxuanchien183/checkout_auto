import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    tz: str = os.getenv("TZ", "Asia/Ho_Chi_Minh")
    run_hour: int = int(os.getenv("RUN_HOUR", "18"))
    run_minute: int = int(os.getenv("RUN_MINUTE", "0"))
    enable_scheduler: bool = os.getenv("ENABLE_SCHEDULER", "false").lower() in ("true", "1", "yes")

    hiwork_home_url: str = os.getenv("HIWORK_HOME_URL", "https://hiwork.biz/user/home/")
    hiwork_cookie: str = os.getenv("HIWORK_COOKIE", "")

    checkout_url: str = os.getenv("CHECKOUT_URL", "https://hiwork.biz/wp-admin/admin-ajax.php")

    app_x_requested_with: str = os.getenv("APP_X_REQUESTED_WITH", "com.hiwork.t.ios")
    app_name: str = os.getenv("APP_NAME", "STYLE-VOOK")
    app_os_name: str = os.getenv("APP_OS_NAME", "ios")
    app_os_type: str = os.getenv("APP_OS_TYPE", "I")
    app_os_version: str = os.getenv("APP_OS_VERSION", "26.1")

    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # Login credentials
    hiwork_email: str = os.getenv("HIWORK_EMAIL", "phanxuanchien183@gmail.com")
    hiwork_password: str = os.getenv("HIWORK_PASSWORD", "Chien@123")

    # Location settings
    base_lat: float = float(os.getenv("BASE_LAT", "10.780584561115997"))
    base_long: float = float(os.getenv("BASE_LONG", "106.72240513265004"))
    location_radius_meters: float = float(os.getenv("LOCATION_RADIUS_METERS", "30.0"))
    current_location: str = os.getenv(
        "CURRENT_LOCATION",
        "Đường D3, Khu phố 39, Phường An Khánh, Thủ Đức, Thành phố Hồ Chí Minh, 71108, Việt Nam",
    )

    # Working time settings
    start_time: str = os.getenv("START_TIME", "09:00")
    end_time: str = os.getenv("END_TIME", "18:00")
    working_time_id: str = os.getenv("WORKING_TIME_ID", "74")
    required: str = os.getenv("REQUIRED", "8")


settings = Settings()


