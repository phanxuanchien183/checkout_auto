import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    tz: str = os.getenv("TZ", "Asia/Ho_Chi_Minh")
    run_hour: int = int(os.getenv("RUN_HOUR", "18"))
    run_minute: int = int(os.getenv("RUN_MINUTE", "0"))

    hiwork_home_url: str = os.getenv("HIWORK_HOME_URL", "https://hiwork.biz/user/home/")
    hiwork_cookie: str = os.getenv("HIWORK_COOKIE", "")

    checkout_url: str = os.getenv("CHECKOUT_URL", "https://hiwork.biz/wp-admin/admin-ajax.php")

    app_x_requested_with: str = os.getenv("APP_X_REQUESTED_WITH", "com.hiwork.t.ios")
    app_name: str = os.getenv("APP_NAME", "STYLE-VOOK")
    app_os_name: str = os.getenv("APP_OS_NAME", "ios")
    app_os_type: str = os.getenv("APP_OS_TYPE", "I")
    app_os_version: str = os.getenv("APP_OS_VERSION", "26.1")

    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()


