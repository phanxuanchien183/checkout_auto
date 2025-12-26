# Hiwork Checkout API Documentation

API để tương tác với Hiwork checkout system.

## 🚀 Chạy API

### Windows:
```bash
scripts\run_api.bat
```

### Linux/Mac:
```bash
chmod +x scripts/run_api.sh
./scripts/run_api.sh
```

### Hoặc trực tiếp:
```bash
python -m uvicorn src.api.main:app --reload
```

API sẽ chạy tại: **http://127.0.0.1:8000**

## 📚 Swagger UI

Mở trình duyệt: **http://127.0.0.1:8000/docs**

Tại đây bạn có thể:
- Xem tất cả API endpoints
- Test trực tiếp từ trình duyệt
- Xem request/response schema

## 🔌 API Endpoints

Tổng cộng có **6 API endpoints**:

1. `POST /api/login` - Đăng nhập
2. `POST /api/checkin` - Checkin
3. `POST /api/checkout` - Checkout
4. `POST /api/geocode` - Lấy địa chỉ từ tọa độ
5. `GET /api/user-info` - Lấy thông tin user
6. `GET /api/cookie` - Lấy cookie hiện tại

---

### 1. POST `/api/login`

Đăng nhập vào Hiwork và lấy cookies.

**Request Body:**
```json
{
  "email": "abc@123",
  "password": ""
}
```

**Giải thích:**
- `email = "abc@123"` + `password = ""` → Dùng email/password mặc định từ `.env`
- `email = "user@example.com"` + `password = "password123"` → Dùng email/password cụ thể

**Response:**
```json
{
  "ok": true,
  "login_success": true,
  "message": "Đăng nhập thành công!",
  "status_code": 200,
  "important_cookies": {
    "APP_LOGIN": "true",
    "IS_LOGIN_BY_SN": "true",
    "USER_ID": "1421",
    "wordpress_logged_in_86e62622839aa200e6eba909bcdda830": "..."
  },
  "cookie_string": "APP_LOGIN=true; IS_LOGIN_BY_SN=true; USER_ID=1421; ..."
}
```

**Ví dụ curl:**
```bash
curl -X POST "http://127.0.0.1:8000/api/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "abc@123", "password": ""}'
```

---

### 2. POST `/api/checkin`

Thực hiện checkin (vào làm).

**Request Body:**
```json
{}
```

Không cần body, server sẽ tự động:
- Lấy nonce từ trang home
- Random tọa độ trong bán kính cấu hình
- Gửi request checkin

**Response:**
```json
{
  "ok": true,
  "step": "checkin",
  "status_code": 200,
  "response": {
    "success": true,
    "company_id": "47"
  },
  "company_id": "47"
}
```

**Ví dụ curl:**
```bash
curl -X POST "http://127.0.0.1:8000/api/checkin" \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

### 3. POST `/api/checkout`

Thực hiện checkout (tan làm).

**Request Body:**
```json
{}
```

**Response:**
```json
{
  "ok": true,
  "step": "checkout",
  "status_code": 200,
  "response": {
    "success": true,
    "company_id": "47"
  },
  "company_id": "47"
}
```

**Ví dụ curl:**
```bash
curl -X POST "http://127.0.0.1:8000/api/checkout" \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

### 4. POST `/api/geocode`

Lấy địa chỉ từ tọa độ GPS.

**Request Body:**
```json
{
  "lat": 10.7923571,
  "long": 106.730847
}
```

**Response:**
```json
{
  "ok": true,
  "display_name": "Kí túc xá Đại học Giao thông Vận tải, Trần Não, Phường An Khánh, Thủ Đức, Thành phố Hồ Chí Minh, 71108, Việt Nam",
  "lat": 10.7923571,
  "long": 106.730847,
  "response": {
    "display_name": "..."
  }
}
```

**Ví dụ curl:**
```bash
curl -X POST "http://127.0.0.1:8000/api/geocode" \
  -H "Content-Type: application/json" \
  -d '{"lat": 10.7923571, "long": 106.730847}'
```

---

### 5. GET `/api/user-info`

Lấy thông tin user từ trang home.

**Request Body:**
Không cần body (GET request)

**Response:**
```json
{
  "ok": true,
  "security_nonce": "abc123...",
  "html_length": 12345,
  "status_code": 200,
  "user_name": "Phan Xuân Chiến",
  "avatar_url": "https://hiwork.biz/wp-content/themes/hiwork/assets/images/avatar_default_list.svg",
  "status": "checked_in",
  "status_text": "Đã checkin, có thể checkout",
  "next_action": "checkout",
  "checkin_button_text": "Trượt để checkin",
  "checkout_button_text": "Trượt để checkout"
}
```

**Giải thích các trường:**
- `status`: `"checked_in"` (đã checkin) hoặc `"checked_out"` (chưa checkin)
- `next_action`: `"checkout"` (nên checkout) hoặc `"checkin"` (nên checkin)

**Ví dụ curl:**
```bash
curl -X GET "http://127.0.0.1:8000/api/user-info"
```

---

### 6. GET `/api/cookie`

Lấy cookie hiện tại đang được sử dụng.

**Request Body:**
Không cần body (GET request)

**Response:**
```json
{
  "ok": true,
  "cookie_from_env": "APP_LOGIN=true; IS_LOGIN_BY_SN=true; USER_ID=1421; ...",
  "cookie_from_session_headers": "APP_LOGIN=true; IS_LOGIN_BY_SN=true; ...",
  "session_cookies": {
    "APP_LOGIN": "true",
    "IS_LOGIN_BY_SN": "true",
    "USER_ID": "1421",
    "wordpress_logged_in_86e62622839aa200e6eba909bcdda830": "..."
  },
  "cookie_string": "APP_LOGIN=true; IS_LOGIN_BY_SN=true; USER_ID=1421; ..."
}
```

**Giải thích:**
- `cookie_from_env`: Cookie từ `.env` file (HIWORK_COOKIE)
- `cookie_from_session_headers`: Cookie từ session headers
- `session_cookies`: Tất cả cookies dạng dictionary
- `cookie_string`: Cookie string đầy đủ để dùng (ưu tiên session, nếu không có thì dùng env)

**Ví dụ curl:**
```bash
curl -X GET "http://127.0.0.1:8000/api/cookie"
```

---

### 7. GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

---

## 📝 Lưu Ý

1. **Cookie phải có sẵn**: 
   - Các API checkin/checkout cần cookie hợp lệ trong `.env` (`HIWORK_COOKIE`)
   - Nếu cookie hết hạn, gọi `/api/login` trước để lấy cookie mới

2. **Cấu hình**:
   - Tất cả cấu hình (tọa độ, giờ làm, v.v.) lấy từ `.env`
   - Xem `src/config.py` để biết các biến cần thiết

3. **Error Handling**:
   - Tất cả API trả về `{"ok": true/false}`
   - Nếu `ok: false` → có field `error` chứa thông báo lỗi

---

## 🧪 Test với Postman

1. Import collection từ Swagger: `http://127.0.0.1:8000/openapi.json`
2. Hoặc tạo request thủ công theo ví dụ curl ở trên

---

## 🔐 Bảo Mật

- API hiện tại chưa có authentication
- Nếu deploy production, nên thêm:
  - API key authentication
  - Rate limiting
  - HTTPS

