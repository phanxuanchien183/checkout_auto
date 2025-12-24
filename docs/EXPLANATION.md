# Giải Thích Chi Tiết Source Code - Hiwork Auto Checkout

## 📁 Tổng Quan Cấu Trúc Dự Án

```
checkout_auto/
├── src/                    # Thư mục chứa source code chính
│   ├── config.py          # Quản lý cấu hình từ .env
│   ├── utils.py           # Các hàm tiện ích
│   ├── hiwork_client.py   # Class chính xử lý checkin/checkout
│   ├── scheduler.py       # Lên lịch chạy tự động
│   └── main.py            # File chạy chính
├── scripts/               # Các script hỗ trợ
│   ├── test.py           # Script test thử ngay
│   ├── run.bat           # Script chạy trên Windows
│   └── run.sh            # Script chạy trên Linux/Mac
├── .env                   # File chứa cấu hình (cookie, tọa độ, v.v.)
├── requirements.txt       # Danh sách thư viện cần cài
└── README.md             # Hướng dẫn sử dụng
```

---

## 📄 File 1: `src/config.py` - Quản Lý Cấu Hình

### Mục đích
File này đọc các thông tin cấu hình từ file `.env` và cung cấp cho toàn bộ dự án sử dụng.

### Giải thích từng phần:

```python
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()  # Đọc file .env và load các biến môi trường
```

**Giải thích:**
- `load_dotenv()`: Đọc file `.env` trong thư mục gốc và biến các dòng thành biến môi trường
- Ví dụ: nếu `.env` có `TZ=Asia/Ho_Chi_Minh` thì sau khi load, `os.getenv("TZ")` sẽ trả về `"Asia/Ho_Chi_Minh"`

---

```python
@dataclass(frozen=True)
class Settings:
```

**Giải thích:**
- `@dataclass`: Là decorator giúp tự động tạo class với các thuộc tính mà không cần viết `__init__`
- `frozen=True`: Làm cho class này không thể thay đổi sau khi tạo (immutable)
- Giống như một object chỉ đọc, tránh bị sửa nhầm

---

### Các Nhóm Cấu Hình:

#### 1. Cấu hình về thời gian chạy:
```python
tz: str = os.getenv("TZ", "Asia/Ho_Chi_Minh")
run_hour: int = int(os.getenv("RUN_HOUR", "18"))
run_minute: int = int(os.getenv("RUN_MINUTE", "0"))
```

**Giải thích:**
- `tz`: Múi giờ (timezone) - mặc định là Hồ Chí Minh
- `run_hour`: Giờ chạy tự động hàng ngày (mặc định 18h = 6 giờ chiều)
- `run_minute`: Phút chạy (mặc định 0 = đúng giờ)
- Nếu file `.env` không có các giá trị này, sẽ dùng giá trị mặc định

**Ví dụ thực tế:**
- Nếu bạn muốn chạy lúc 8h30 sáng, set trong `.env`:
  ```
  RUN_HOUR=8
  RUN_MINUTE=30
  ```

---

#### 2. Cấu hình về Hiwork:
```python
hiwork_home_url: str = os.getenv("HIWORK_HOME_URL", "https://hiwork.biz/user/home/")
hiwork_cookie: str = os.getenv("HIWORK_COOKIE", "")
checkout_url: str = os.getenv("CHECKOUT_URL", "https://hiwork.biz/wp-admin/admin-ajax.php")
```

**Giải thích:**
- `hiwork_home_url`: URL trang chủ để lấy security-nonce
- `hiwork_cookie`: Cookie đăng nhập (copy từ trình duyệt)
  - Cookie này giúp server biết bạn đã đăng nhập
  - Giống như "thẻ ra vào" để vào hệ thống
- `checkout_url`: Địa chỉ API để gửi request checkin/checkout

---

#### 3. Cấu hình giả lập app iOS:
```python
app_x_requested_with: str = os.getenv("APP_X_REQUESTED_WITH", "com.hiwork.t.ios")
app_name: str = os.getenv("APP_NAME", "STYLE-VOOK")
app_os_name: str = os.getenv("APP_OS_NAME", "ios")
app_os_type: str = os.getenv("APP_OS_TYPE", "I")
app_os_version: str = os.getenv("APP_OS_VERSION", "26.1")
```

**Giải thích:**
- Các header này giả lập như đang dùng app iOS
- Server Hiwork sẽ nghĩ request đến từ ứng dụng di động, không phải từ script tự động

---

#### 4. Cấu hình về vị trí:
```python
base_lat: float = float(os.getenv("BASE_LAT", "10.780584561115997"))
base_long: float = float(os.getenv("BASE_LONG", "106.72240513265004"))
location_radius_meters: float = float(os.getenv("LOCATION_RADIUS_METERS", "30.0"))
current_location: str = os.getenv("CURRENT_LOCATION", "Đường D3, Khu phố 39...")
```

**Giải thích:**
- `base_lat`, `base_long`: Tọa độ gốc (vĩ độ và kinh độ) của văn phòng
- `location_radius_meters`: Bán kính ngẫu nhiên (30 mét)
  - Mỗi lần checkin/checkout sẽ tạo tọa độ ngẫu nhiên trong vòng 30m xung quanh điểm gốc
  - Tránh bị phát hiện vì checkin cùng 1 tọa độ mãi
- `current_location`: Địa chỉ văn phòng dạng text

**Ví dụ thực tế:**
- Điểm gốc: `10.780584, 106.722405`
- Mỗi lần chạy sẽ random 1 điểm cách điểm gốc từ 0-30 mét
- Lần 1: `10.780590, 106.722410`
- Lần 2: `10.780575, 106.722400`
- Lần 3: `10.780600, 106.722415`
- → Trông như checkin từ vị trí thật

---

#### 5. Cấu hình về giờ làm việc:
```python
start_time: str = os.getenv("START_TIME", "09:00")
end_time: str = os.getenv("END_TIME", "18:00")
working_time_id: str = os.getenv("WORKING_TIME_ID", "74")
required: str = os.getenv("REQUIRED", "8")
```

**Giải thích:**
- `start_time`: Giờ vào làm (9h sáng)
- `end_time`: Giờ tan làm (6h chiều)
- `working_time_id`: ID ca làm việc trong hệ thống Hiwork (mỗi công ty/ca khác nhau)
- `required`: Số giờ làm việc bắt buộc (8 tiếng)

---

```python
settings = Settings()  # Tạo 1 object global để dùng chung
```

**Giải thích:**
- Tạo 1 instance duy nhất của Settings
- Các file khác import và dùng: `from .config import settings`

---

## 📄 File 2: `src/utils.py` - Hàm Tiện Ích

### Mục đích
Chứa các hàm helper nhỏ, hiện tại chỉ có 1 hàm để tìm security-nonce trong HTML.

```python
import re

NONCE_REGEX = re.compile(r'id="security-nonce"[^>]*value="([^"]+)"', re.IGNORECASE)
```

**Giải thích:**
- `re.compile()`: Biên dịch sẵn pattern regex để tái sử dụng (nhanh hơn)
- Pattern này tìm thẻ HTML kiểu:
  ```html
  <input id="security-nonce" name="security-nonce" value="abc123xyz">
  ```
- `re.IGNORECASE`: Không phân biệt chữ hoa/thường

**Ví dụ:**
- HTML: `<input type="hidden" id="security-nonce" value="94f6bcdef2">`
- Regex sẽ bắt được: `94f6bcdef2`

---

```python
def extract_security_nonce(html: str) -> str:
    """
    Tìm input:
    <input type="hidden" id="security-nonce" name="security-nonce" value="...">
    """
    m = NONCE_REGEX.search(html)
    return m.group(1).strip() if m else ""
```

**Giải thích:**
- Nhận vào chuỗi HTML
- Dùng regex tìm kiếm
- Nếu tìm thấy: trả về giá trị trong group(1) (phần trong ngoặc đơn của regex)
- Nếu không tìm thấy: trả về chuỗi rỗng

**Tại sao cần security-nonce?**
- Security-nonce (Number Used Once) là token bảo mật
- Server tạo ra mỗi khi load trang
- Khi gửi form, phải kèm nonce này
- Server check nonce để chống fake request (CSRF attack)

---

## 📄 File 3: `src/hiwork_client.py` - Core Logic

Đây là file quan trọng nhất, chứa tất cả logic chính.

### Import các thư viện:

```python
import requests          # Gửi HTTP request
from bs4 import BeautifulSoup  # Parse HTML
from typing import Dict, Any, Tuple  # Type hints
import urllib3          # Tắt warning SSL
import random, math     # Tính toán tọa độ ngẫu nhiên

from .config import settings
from .utils import extract_security_nonce
```

---

```python
# Tắt cảnh báo SSL cho môi trường dev/test (có thể có self-signed cert)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
```

**Giải thích:**
- Khi dùng `verify=False` trong requests, sẽ có warning SSL
- Dòng này tắt warning để log sạch hơn
- **Lưu ý**: Chỉ dùng cho test, production nên dùng cert đúng

---

### Class HiworkClient

#### `__init__` - Khởi tạo:

```python
def __init__(self) -> None:
    self.session = requests.Session()
```

**Giải thích:**
- `Session()`: Tạo 1 session HTTP
- Session giúp tái sử dụng kết nối, tự động giữ cookie giữa các request
- Giống như mở trình duyệt 1 lần, các tab sau dùng chung

---

```python
self.session.headers.update({
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Connection": "keep-alive",
    "User-Agent": "Mozilla/5.0 (Linux; Android 14; wv)...",
    "X-Requested-With": settings.app_x_requested_with,
    "app_name": settings.app_name,
    ...
})
```

**Giải thích:**
- Set các header mặc định cho mọi request
- `User-Agent`: Giả lập như đang dùng trình duyệt Android
- `X-Requested-With`, `app_name`, etc: Giả lập app iOS
- Server sẽ nghĩ request từ mobile app, không phải script

---

```python
if settings.hiwork_cookie:
    self.session.headers["Cookie"] = settings.hiwork_cookie
```

**Giải thích:**
- Thêm cookie đăng nhập vào header
- Cookie này cho server biết bạn đã login
- Nếu không có cookie → server sẽ reject vì chưa đăng nhập

---

#### `generate_random_coordinates()` - Tạo tọa độ ngẫu nhiên:

```python
@staticmethod
def generate_random_coordinates(base_lat: float, base_long: float, radius_meters: float = 30.0) -> Tuple[str, str]:
```

**Giải thích:**
- `@staticmethod`: Method không cần `self`, có thể gọi mà không cần tạo object
- Nhận vào: tọa độ gốc + bán kính
- Trả về: tuple 2 string (lat, long)

---

**Bước 1: Chuyển đổi mét sang độ**
```python
# 1 độ vĩ độ ≈ 111,000 mét
# 1 độ kinh độ ≈ 111,000 * cos(vĩ độ) mét
lat_rad = math.radians(base_lat)
meters_per_degree_lat = 111000.0
meters_per_degree_long = 111000.0 * math.cos(lat_rad)
```

**Giải thích:**
- Trái đất là hình cầu, 1 độ vĩ độ ≈ 111km
- Kinh độ thì tùy vị trí: ở xích đạo dài nhất, càng lên cực càng ngắn
- `math.cos(lat_rad)`: Hệ số điều chỉnh theo vĩ độ

**Ví dụ cụ thể:**
- Ở Hồ Chí Minh (vĩ độ ~10.7°):
  - 1 độ vĩ độ = 111,000m
  - 1 độ kinh độ ≈ 111,000 × cos(10.7°) ≈ 109,000m

---

**Bước 2: Tạo góc và khoảng cách ngẫu nhiên**
```python
angle = random.uniform(0, 2 * math.pi)  # Góc 0-360 độ
distance = math.sqrt(random.uniform(0, radius_meters ** 2))
```

**Giải thích:**
- `angle`: Random góc từ 0 đến 2π (0-360°)
  - 0° = hướng Đông
  - 90° = hướng Bắc
  - 180° = hướng Tây
  - 270° = hướng Nam
- `distance`: Khoảng cách random từ 0 đến bán kính
  - Dùng `sqrt(random())` để phân bố đều trong hình tròn
  - Nếu dùng `random()` thẳng sẽ tập trung ở tâm

**Tại sao dùng sqrt?**
- Diện tích hình tròn tăng theo bình phương bán kính (πr²)
- Nếu random thẳng distance, sẽ có nhiều điểm ở tâm hơn ngoài rìa
- Dùng sqrt để cân bằng phân bố

---

**Bước 3: Tính offset (độ lệch)**
```python
lat_offset = (distance * math.cos(angle)) / meters_per_degree_lat
long_offset = (distance * math.sin(angle)) / meters_per_degree_long
```

**Giải thích:**
- Tách distance thành 2 thành phần x, y:
  - `cos(angle)`: Thành phần theo vĩ độ (Nam-Bắc)
  - `sin(angle)`: Thành phần theo kinh độ (Đông-Tây)
- Chia cho `meters_per_degree` để chuyển từ mét sang độ

**Ví dụ cụ thể:**
- Giả sử: `angle = 45°` (Đông Bắc), `distance = 20m`
- `cos(45°) = 0.707` → offset vĩ độ = `20 × 0.707 / 111000 = 0.0001273°`
- `sin(45°) = 0.707` → offset kinh độ = `20 × 0.707 / 109000 = 0.0001298°`

---

**Bước 4: Tính tọa độ mới**
```python
new_lat = base_lat + lat_offset
new_long = base_long + long_offset
return (f"{new_lat:.15f}", f"{new_long:.15f}")
```

**Giải thích:**
- Cộng offset vào tọa độ gốc
- Format với 15 chữ số thập phân để giữ độ chính xác
- Trả về dạng string vì dễ xử lý

**Ví dụ hoàn chỉnh:**
- Input: `(10.780584, 106.722405, 30.0)`
- Output có thể là: `("10.780590123456789", "106.722410987654321")`
- Điểm này cách điểm gốc khoảng 0-30 mét

---

#### `fetch_security_nonce()` - Lấy nonce:

```python
def fetch_security_nonce(self) -> str:
    r = self.session.get(settings.hiwork_home_url, timeout=30, verify=False)
    r.raise_for_status()
```

**Giải thích:**
- GET request đến trang home
- `timeout=30`: Đợi tối đa 30 giây
- `verify=False`: Không kiểm tra SSL cert
- `raise_for_status()`: Throw exception nếu HTTP error (4xx, 5xx)

---

```python
# Cách 1: regex (nhanh)
nonce = extract_security_nonce(r.text)
if nonce:
    return nonce
```

**Giải thích:**
- Thử tìm bằng regex trước (nhanh)
- Nếu tìm thấy thì return luôn

---

```python
# Cách 2: parse HTML (phòng khi markup đổi)
soup = BeautifulSoup(r.text, "html.parser")
el = soup.select_one('input#security-nonce[name="security-nonce"]')
return (el.get("value") or "").strip() if el else ""
```

**Giải thích:**
- Nếu regex không tìm thấy, dùng BeautifulSoup
- BeautifulSoup parse HTML thành cây DOM, dễ tìm kiếm hơn
- `select_one()`: Tìm element bằng CSS selector
- Trả về value hoặc chuỗi rỗng

**Tại sao cần 2 cách?**
- Regex nhanh nhưng dễ bị fail nếu HTML format thay đổi
- BeautifulSoup chậm hơn nhưng mạnh mẽ hơn
- Dùng cả 2 cho chắc chắn

---

#### `_send_attendance_request()` - Gửi request chung:

```python
def _send_attendance_request(self, nonce: str, action: str, referer_type: str) -> requests.Response:
```

**Giải thích:**
- Method private (bắt đầu bằng `_`)
- Xử lý logic chung cho cả checkin và checkout
- `action`: "user_checkin_gps" hoặc "user_checkout_gps"
- `referer_type`: "checkin" hoặc "checkout"

---

```python
extra_headers = {
    "Origin": "https://hiwork.biz",
    "Referer": "https://hiwork.biz/user/share-location/",
}
```

**Giải thích:**
- `Origin`: Server biết request từ domain nào
- `Referer`: Server biết bạn đến từ trang nào
- Cần thiết để server không reject (anti-CSRF)

---

```python
checkin_lat, checkin_long = self.generate_random_coordinates(
    settings.base_lat,
    settings.base_long,
    radius_meters=settings.location_radius_meters,
)
```

**Giải thích:**
- Mỗi lần gọi, tạo tọa độ mới trong vòng 30m
- Không dùng tọa độ cố định tránh bị phát hiện

---

```python
referer = f"/user/share-location/?type={referer_type}&time_id={settings.working_time_id}&required={settings.required}&appt=N"
```

**Giải thích:**
- Tạo URL referer động
- Server dùng để validate request có hợp lệ không
- `type`: checkin hoặc checkout
- `time_id`, `required`: ID ca làm việc

---

```python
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
```

**Giải thích:**
- Dữ liệu gửi lên server (form data)
- Giống như điền form trên web rồi ấn Submit
- `action`: Cho server biết là checkin hay checkout
- `security-nonce`: Token bảo mật
- Các field khác: thông tin ca làm, tọa độ, v.v.

---

```python
r = self.session.post(
    settings.checkout_url,
    data=data,
    headers=extra_headers,
    timeout=30,
    verify=False,
)
r.raise_for_status()
return r
```

**Giải thích:**
- POST dữ liệu lên API endpoint
- Kèm data và headers vừa chuẩn bị
- Throw exception nếu lỗi
- Trả về response object

---

#### `checkout()` và `checkin()` - Wrapper methods:

```python
def checkout(self, nonce: str) -> requests.Response:
    return self._send_attendance_request(nonce, "user_checkout_gps", "checkout")

def checkin(self, nonce: str) -> requests.Response:
    return self._send_attendance_request(nonce, "user_checkin_gps", "checkin")
```

**Giải thích:**
- Methods đơn giản, chỉ gọi `_send_attendance_request` với params khác nhau
- `checkout`: `action = "user_checkout_gps"`, `type = "checkout"`
- `checkin`: `action = "user_checkin_gps"`, `type = "checkin"`
- Tránh duplicate code

---

#### `_parse_response()` - Parse kết quả:

```python
def _parse_response(self, resp: requests.Response, step: str) -> Dict[str, Any]:
```

**Giải thích:**
- Parse và validate response từ server
- Trả về dict chuẩn hóa để dễ xử lý

---

```python
try:
    data = resp.json()  # Parse JSON
    is_success = isinstance(data, dict) and data.get("success") is True
```

**Giải thích:**
- Thử parse response thành JSON
- Check xem có `success: true` không
- Server trả về dạng:
  ```json
  {
    "success": true,
    "company_id": "47"
  }
  ```

---

```python
if is_success:
    company_id = data.get("company_id", "N/A")
    return {
        "ok": True,
        "step": step,
        "status_code": resp.status_code,
        "response": data,
        "company_id": company_id,
    }
```

**Giải thích:**
- Nếu thành công: return dict với `ok: True`
- Kèm theo company_id và response gốc
- `step`: "checkin" hoặc "checkout" để biết đang làm gì

---

```python
else:
    return {
        "ok": False,
        "error": "Response không có success: true",
        ...
    }
except ValueError:
    return {
        "ok": False,
        "error": "Response không phải JSON",
        ...
    }
```

**Giải thích:**
- Nếu không có `success: true`: trả về lỗi
- Nếu không parse được JSON: trả về lỗi
- Có 3 trường hợp:
  1. Success → `ok: True`
  2. Response không success → `ok: False`
  3. Response không phải JSON → `ok: False`

---

#### `run_checkout()` và `run_checkin()` - Chạy full flow:

```python
def run_checkout(self) -> Dict[str, Any]:
    # Bước 1: Lấy nonce
    nonce = self.fetch_security_nonce()
    if not nonce:
        return {"ok": False, "error": "Không tìm thấy nonce..."}
```

**Giải thích:**
- Bước đầu: fetch nonce từ home page
- Nếu không lấy được → return lỗi ngay

---

```python
try:
    resp = self.checkout(nonce)  # Bước 2: Gọi checkout
except requests.HTTPError as e:
    return {"ok": False, "error": f"HTTPError: {e}", ...}
except Exception as e:
    return {"ok": False, "error": str(e)}
```

**Giải thích:**
- Thử gọi checkout với nonce vừa lấy
- Bắt các exception:
  - `HTTPError`: Lỗi HTTP (404, 500, etc)
  - `Exception`: Lỗi khác (network, timeout, etc)
- Return dict lỗi nếu có exception

---

```python
return self._parse_response(resp, "checkout")  # Bước 3: Parse response
```

**Giải thích:**
- Nếu không có exception: parse response
- Trả về kết quả đã chuẩn hóa

**Flow hoàn chỉnh:**
1. Lấy nonce → Nếu fail: return lỗi
2. Gọi API checkout → Nếu fail: return lỗi
3. Parse response → Return kết quả

`run_checkin()` cũng tương tự, chỉ khác gọi `self.checkin()` thay vì `self.checkout()`.

---

#### `run_once()` - Alias:

```python
def run_once(self) -> Dict[str, Any]:
    return self.run_checkout()
```

**Giải thích:**
- Method cũ, giữ lại để tương thích
- Scheduler gọi `run_once()` → sẽ chạy checkout
- Nếu muốn chạy checkin, phải gọi `run_checkin()` riêng

---

## 📄 File 4: `src/scheduler.py` - Lên Lịch Chạy

```python
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
```

**Giải thích:**
- `APScheduler`: Thư viện lên lịch chạy job tự động
- `BlockingScheduler`: Scheduler chạy blocking (chờ không làm gì khác)
- `CronTrigger`: Trigger kiểu cron (giống cron job Linux)
- `pytz`: Thư viện xử lý timezone

---

```python
def job():
    client = HiworkClient()
    result = client.run_once()
    logger.info("JOB_RESULT: %s", result)
```

**Giải thích:**
- Hàm này sẽ được scheduler gọi
- Tạo client → chạy checkout → log kết quả
- Đơn giản và rõ ràng

---

```python
def start_scheduler():
    tz = pytz.timezone(settings.tz)  # Timezone từ config
    sched = BlockingScheduler(timezone=tz)  # Tạo scheduler
```

**Giải thích:**
- Load timezone từ settings (Asia/Ho_Chi_Minh)
- Tạo scheduler với timezone đó
- Quan trọng: phải set timezone đúng để chạy đúng giờ địa phương

---

```python
trigger = CronTrigger(
    hour=settings.run_hour,    # Giờ chạy (18)
    minute=settings.run_minute, # Phút chạy (0)
    timezone=tz
)
```

**Giải thích:**
- Tạo trigger kiểu cron
- Chạy mỗi ngày lúc `run_hour:run_minute`
- Ví dụ: `18:00` = 6 giờ chiều hàng ngày

**So sánh cron:**
```
Cron Linux:    0 18 * * *    (mỗi ngày 18:00)
CronTrigger:   hour=18, minute=0
```

---

```python
sched.add_job(
    job,                          # Hàm cần chạy
    trigger,                      # Khi nào chạy
    id="hiwork_checkout_job",     # ID để tham chiếu
    replace_existing=True,        # Replace nếu ID đã tồn tại
    max_instances=1,              # Chỉ 1 instance chạy cùng lúc
    coalesce=True,                # Nếu miss mấy lần thì chạy 1 lần thôi
)
```

**Giải thích:**
- `job`: Function sẽ được gọi
- `trigger`: Lịch chạy
- `id`: Tên job, dùng để quản lý
- `replace_existing`: Nếu job đã có thì thay thế
- `max_instances=1`: Không cho chạy song song
  - Ví dụ: job chưa xong mà đến giờ chạy lại → đợi job cũ xong
- `coalesce=True`: Nếu miss nhiều lần (máy tắt, v.v.) thì chạy 1 lần thôi, không chạy bù

**Ví dụ thực tế:**
- Job chạy lúc 18:00
- Máy tắt từ 17:00 đến 19:00
- Máy bật lại 19:00 → scheduler sẽ không chạy bù

---

```python
logger.info("Scheduler started: daily at %02d:%02d (%s)", ...)
sched.start()  # Bắt đầu scheduler (blocking)
```

**Giải thích:**
- Log thông báo scheduler đã start
- `sched.start()`: Chạy scheduler
- **Blocking**: Chương trình sẽ đứng ở đây, không chạy tiếp
- Chờ đến giờ → chạy job → chờ tiếp...

---

## 📄 File 5: `src/main.py` - Entry Point

```python
def main():
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
```

**Giải thích:**
- Setup logging cho toàn bộ app
- `level`: Mức log (INFO, DEBUG, ERROR, etc) từ config
- `format`: Format log message
  - `%(asctime)s`: Thời gian
  - `%(levelname)s`: Level (INFO, ERROR, etc)
  - `%(name)s`: Logger name
  - `%(message)s`: Nội dung log

**Ví dụ log:**
```
2025-12-23 18:00:00,123 | INFO | checkout_auto | JOB_RESULT: {'ok': True, ...}
```

---

```python
start_scheduler()
```

**Giải thích:**
- Gọi hàm start scheduler
- Chương trình sẽ chạy mãi ở đây
- Chỉ tắt khi Ctrl+C hoặc kill process

---

```python
if __name__ == "__main__":
    main()
```

**Giải thích:**
- Điều kiện check xem file có được chạy trực tiếp không
- Nếu `python main.py` → `__name__` = `"__main__"` → chạy `main()`
- Nếu `import main` → không chạy

---

## 📄 File 6: `scripts/test.py` - Test Script

```python
sys.path.insert(0, str(Path(__file__).parent.parent))
```

**Giải thích:**
- Thêm thư mục gốc vào Python path
- Để có thể import `src.config`, `src.hiwork_client`
- `Path(__file__).parent.parent`: Lên 2 cấp từ test.py → thư mục gốc

**Cấu trúc:**
```
checkout_auto/          ← .parent.parent
├── scripts/
│   └── test.py        ← __file__
└── src/
    └── config.py
```

---

```python
def main():
    logger.info("=" * 60)
    logger.info("Bắt đầu test checkout...")
    
    client = HiworkClient()
    result = client.run_once()
    
    if result.get("ok"):
        logger.info("✅ THÀNH CÔNG!")
        logger.info(f"Response: {result['response']}")
    else:
        logger.error("❌ THẤT BẠI!")
        logger.error(f"Error: {result.get('error')}")
```

**Giải thích:**
- Tạo client và chạy ngay 1 lần
- Không đợi scheduler
- In kết quả ra console
- Return 0 nếu thành công, 1 nếu thất bại (cho script shell)

**Khi nào dùng:**
- Test xem config có đúng không
- Test xem cookie còn hạn không
- Debug khi có lỗi

---

## 🔄 Luồng Chạy Tổng Thể

### Khi chạy `python -m src.main`:

1. **main.py được execute**
   - Setup logging
   - Gọi `start_scheduler()`

2. **Scheduler khởi động**
   - Load config từ .env
   - Tạo CronTrigger với giờ chạy
   - Add job vào scheduler
   - Start và blocking

3. **Đợi đến giờ...**
   - Scheduler chờ đến 18:00 (hoặc giờ config)

4. **Giờ đã đến! Chạy job:**
   - Tạo `HiworkClient()`
   - Gọi `run_once()` → `run_checkout()`

5. **Trong run_checkout():**
   ```
   a. fetch_security_nonce()
      → GET trang home
      → Parse HTML tìm nonce
      → Trả về nonce hoặc ""
   
   b. Nếu có nonce:
      → generate_random_coordinates()
      → Tạo tọa độ random trong 30m
      
   c. checkout(nonce)
      → _send_attendance_request()
      → POST data lên API
      → Nhận response
   
   d. _parse_response()
      → Parse JSON
      → Check success: true
      → Return kết quả
   ```

6. **Log kết quả**
   - In ra console/file
   - Xong 1 lần chạy

7. **Quay lại bước 3**
   - Đợi đến 18:00 ngày mai
   - Lặp lại...

---

### Khi chạy `python scripts/test.py`:

1. **test.py được execute**
   - Setup logging
   - Tạo client

2. **Chạy ngay lập tức**
   - Không đợi scheduler
   - Gọi `client.run_once()`
   - Chạy flow từ bước 5 ở trên

3. **In kết quả và thoát**
   - Không chạy lại
   - Exit với code 0 (success) hoặc 1 (fail)

---

## 💡 Các Khái Niệm Quan Trọng

### 1. Session vs Request
```python
# Không dùng session (mỗi lần tạo kết nối mới):
requests.get(url1)  # Kết nối 1
requests.get(url2)  # Kết nối 2

# Dùng session (tái sử dụng kết nối):
session = requests.Session()
session.get(url1)  # Kết nối 1
session.get(url2)  # Dùng lại kết nối 1
```

**Lợi ích:**
- Nhanh hơn
- Tự động giữ cookie
- Header chung cho tất cả request

---

### 2. Security Nonce
```
User                Server
  |                    |
  |------ GET home --->|
  |<-- nonce: abc123 --|
  |                    |
  |-- POST checkout -->|
  |   + nonce: abc123  |
  |                    |
  |<---- Success ------|
```

**Nếu không có nonce:**
```
Hacker                Server
  |                    |
  |-- POST checkout -->| ❌ Reject!
  |   (no nonce)       | (Missing nonce)
```

---

### 3. Tại Sao Cần Random Tọa Độ

**Không random:**
```
Day 1: (10.780584, 106.722405) ✓
Day 2: (10.780584, 106.722405) ✓
Day 3: (10.780584, 106.722405) ✓ ← Nghi ngờ!
```

**Có random:**
```
Day 1: (10.780590, 106.722410) ✓
Day 2: (10.780575, 106.722400) ✓
Day 3: (10.780600, 106.722415) ✓ ← Trông tự nhiên
```

---

## 📚 Tóm Tắt

### Các File Chính:
1. **config.py**: Quản lý cấu hình từ .env
2. **utils.py**: Hàm helper (tìm nonce)
3. **hiwork_client.py**: Core logic (checkin/checkout)
4. **scheduler.py**: Lên lịch chạy tự động
5. **main.py**: Entry point

### Flow Chính:
1. Load config từ .env
2. Scheduler đợi đến giờ
3. Lấy nonce từ home page
4. Random tọa độ trong 30m
5. POST lên API với nonce + tọa độ
6. Parse response và log kết quả
7. Đợi đến lần chạy tiếp theo

### Các Tính Năng:
- ✅ Tự động chạy hàng ngày
- ✅ Random tọa độ tránh phát hiện
- ✅ Validate response đúng chuẩn
- ✅ Error handling đầy đủ
- ✅ Logging chi tiết
- ✅ Test script riêng

Nếu còn phần nào chưa rõ, cứ hỏi mình nhé! 😊

