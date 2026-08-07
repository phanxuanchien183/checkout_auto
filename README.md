## checkout_auto

### Setup
1) Copy `.env.example` -> `.env` và điền `HIWORK_COOKIE`.
2) `pip install -r requirements.txt`
3) `python -m src.main`

### Notes
- Script chạy tự động lúc 18:00 theo TZ Asia/Ho_Chi_Minh mặc định đã được **TẮT** (`ENABLE_SCHEDULER=false`).
- Nếu muốn bật lại tính năng chạy tự động lúc 18:00, thêm `ENABLE_SCHEDULER=true` vào file `.env`.
- Bước hiện tại: chỉ lấy `security-nonce`.
- Khi có curl checkout, sẽ map vào `HiworkClient.checkout()`.
