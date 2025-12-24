# Hiwork Module Structure

Module này được tổ chức thành các components riêng biệt để dễ quản lý và bảo trì.

## Cấu Trúc

```
src/hiwork/
├── __init__.py      # Export HiworkClient
├── client.py        # Class chính HiworkClient (quản lý session)
├── auth.py          # Authentication (login, fetch_login_nonce)
├── user.py          # User info (fetch_user_info)
├── geocode.py       # Geocoding (reverse_geocode)
├── attendance.py    # Attendance (checkin, checkout, run_checkout, run_checkin)
└── utils.py         # Utils (generate_random_coordinates, fetch_security_nonce)
```

## Các Components

### 1. `client.py` - HiworkClient Class
- Quản lý session HTTP
- Compose các components lại với nhau
- Cung cấp interface thống nhất

### 2. `auth.py` - Authentication
- `fetch_login_nonce()`: Lấy nonce từ trang login
- `login()`: Đăng nhập và lấy cookies

### 3. `user.py` - User Info
- `fetch_user_info()`: Lấy thông tin user từ trang home

### 4. `geocode.py` - Geocoding
- `reverse_geocode()`: Lấy địa chỉ từ tọa độ GPS

### 5. `attendance.py` - Attendance
- `checkin()`: Gửi request checkin
- `checkout()`: Gửi request checkout
- `run_checkin()`: Chạy checkin đầy đủ
- `run_checkout()`: Chạy checkout đầy đủ
- `_send_attendance_request()`: Request chung cho checkin/checkout
- `_parse_response()`: Parse và validate response

### 6. `utils.py` - Utilities
- `generate_random_coordinates()`: Tạo tọa độ ngẫu nhiên
- `fetch_security_nonce()`: Lấy nonce từ trang home

## Cách Sử Dụng

```python
from src.hiwork import HiworkClient

client = HiworkClient()

# Authentication
result = client.login("abc@123")

# User info
info = client.fetch_user_info()

# Geocoding
location = client.reverse_geocode(10.78, 106.72)

# Attendance
checkout_result = client.run_checkout()
checkin_result = client.run_checkin()
```

## Lợi Ích

1. **Dễ bảo trì**: Mỗi component độc lập, dễ sửa lỗi
2. **Dễ test**: Có thể test từng component riêng
3. **Dễ mở rộng**: Thêm tính năng mới không ảnh hưởng code cũ
4. **Code sạch**: Tách biệt concerns, dễ đọc hơn

