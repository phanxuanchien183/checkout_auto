from fastapi import FastAPI
from pydantic import BaseModel

# from src.hiwork import HiworkClient
from src.hiwork_client import HiworkClient
from src.scheduler import start_scheduler  # ✅ thêm dòng này



app = FastAPI(title="Hiwork Checkout API", version="1.0.0")

# ✅ Start scheduler khi app khởi động (KHÔNG chạy lúc import)
@app.on_event("startup")
def on_startup():
    start_scheduler()



class LoginRequest(BaseModel):
    email: str | None = None
    password: str | None = None


class GeocodeRequest(BaseModel):
    lat: float
    long: float


def get_client() -> HiworkClient:
    """
    Tạo HiworkClient mới cho mỗi request.
    Nếu sau này bạn muốn dùng session pool hoặc cache thì có thể sửa ở đây.
    """
    return HiworkClient()


@app.post("/api/login")
async def api_login(body: LoginRequest):
    """
    Đăng nhập Hiwork.

    - Nếu email = "abc@123" và password trống/None → dùng email/password mặc định trong .env
    - Nếu email là email thật → password bắt buộc, cả 2 phải hợp lệ
    """
    client = get_client()
    result = client.login(email=body.email, password=body.password)
    return result


@app.post("/api/checkin")
async def api_checkin():
    """
    Thực hiện checkin:
    - Lấy nonce
    - Random tọa độ trong bán kính cấu hình
    - Gửi request user_checkin_gps
    """
    client = get_client()
    result = client.run_checkin()
    return result


@app.post("/api/checkout")
async def api_checkout():
    """
    Thực hiện checkout:
    - Lấy nonce
    - Random tọa độ trong bán kính cấu hình
    - Gửi request user_checkout_gps
    """
    client = get_client()
    result = client.run_checkout()
    return result


@app.post("/api/geocode")
async def api_geocode(body: GeocodeRequest):
    """
    Lấy địa chỉ (display_name) từ tọa độ GPS.
    """
    client = get_client()
    result = client.reverse_geocode(body.lat, body.long)
    return result


@app.get("/api/user-info")
async def api_user_info():
    """
    Lấy thông tin user từ trang home:
    - Tên user
    - Avatar URL
    - Trạng thái checkin/checkout (đã checkin hay chưa)
    - Security nonce
    """
    client = get_client()
    result = client.fetch_user_info()
    return result


@app.get("/health")
async def health():
    return {"status": "ok"}


