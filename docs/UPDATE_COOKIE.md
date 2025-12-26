# Hướng Dẫn Cập Nhật Cookie

## Cách 1: Dùng Script PowerShell (Windows)

```powershell
.\scripts\update_cookie.ps1
```

## Cách 2: Cập Nhật Thủ Công

Mở file `.env` và tìm dòng `HIWORK_COOKIE`, sau đó thay thế bằng cookie mới:

```env
HIWORK_COOKIE=wordpress_sec_86e62622839aa200e6eba909bcdda830=phanxuanchien183%40gmail.com%7C1797862216%7CSwksqX7t2HXJqi9k1ZE9BGfC3dm4VAk405kBXeJpM6d%7Cf213846fe353f6ef4c2853444a60cea7e84ba2308f26085f42446548738e42cd; wordpress_logged_in_86e62622839aa200e6eba909bcdda830=phanxuanchien183%40gmail.com%7C1797862216%7CSwksqX7t2HXJqi9k1ZE9BGfC3dm4VAk405kBXeJpM6d%7C36e6a200b3b50cd9fd07d14eadbd36ae25278d0f37e303a12f00534e8202f5d5; USER_ID=1421; IS_LOGIN_BY_SN=true; APP_LOGIN=true
```

## Cách 3: Lấy Cookie Từ API Login

Sau khi login thành công qua API `/api/login`, copy `cookie_string` từ response và paste vào `.env`.

## Cookie Hiện Tại (Đã Cập Nhật)

Cookie đã được cập nhật với giá trị mới từ response login:

```
wordpress_sec_86e62622839aa200e6eba909bcdda830=phanxuanchien183%40gmail.com%7C1797862216%7CSwksqX7t2HXJqi9k1ZE9BGfC3dm4VAk405kBXeJpM6d%7Cf213846fe353f6ef4c2853444a60cea7e84ba2308f26085f42446548738e42cd; wordpress_logged_in_86e62622839aa200e6eba909bcdda830=phanxuanchien183%40gmail.com%7C1797862216%7CSwksqX7t2HXJqi9k1ZE9BGfC3dm4VAk405kBXeJpM6d%7C36e6a200b3b50cd9fd07d14eadbd36ae25278d0f37e303a12f00534e8202f5d5; USER_ID=1421; IS_LOGIN_BY_SN=true; APP_LOGIN=true
```

## Kiểm Tra Cookie

Sau khi cập nhật, bạn có thể kiểm tra bằng:

1. **API endpoint:**
   ```bash
   curl -X GET "http://127.0.0.1:8000/api/cookie"
   ```

2. **Hoặc test checkin/checkout:**
   ```bash
   curl -X POST "http://127.0.0.1:8000/api/user-info"
   ```

## Lưu Ý

- Cookie có thể hết hạn sau một thời gian
- Nếu các API trả về lỗi "cookie hết hạn", cần login lại và cập nhật cookie mới
- Cookie được lưu trong `.env` file, không commit lên git (đã có trong `.gitignore`)

