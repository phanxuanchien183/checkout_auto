# Script để cập nhật HIWORK_COOKIE trong file .env
# Sử dụng: .\scripts\update_cookie.ps1

$cookieString = "wordpress_sec_86e62622839aa200e6eba909bcdda830=phanxuanchien183%40gmail.com%7C1797862216%7CSwksqX7t2HXJqi9k1ZE9BGfC3dm4VAk405kBXeJpM6d%7Cf213846fe353f6ef4c2853444a60cea7e84ba2308f26085f42446548738e42cd; wordpress_logged_in_86e62622839aa200e6eba909bcdda830=phanxuanchien183%40gmail.com%7C1797862216%7CSwksqX7t2HXJqi9k1ZE9BGfC3dm4VAk405kBXeJpM6d%7C36e6a200b3b50cd9fd07d14eadbd36ae25278d0f37e303a12f00534e8202f5d5; USER_ID=1421; IS_LOGIN_BY_SN=true; APP_LOGIN=true"

$envFile = ".env"

# Kiểm tra file .env có tồn tại không
if (Test-Path $envFile) {
    Write-Host "✅ Tìm thấy file .env" -ForegroundColor Green
    
    # Đọc nội dung file
    $content = Get-Content $envFile -Raw
    
    # Kiểm tra xem có dòng HIWORK_COOKIE không
    if ($content -match "HIWORK_COOKIE=") {
        # Thay thế dòng HIWORK_COOKIE cũ
        $content = $content -replace "HIWORK_COOKIE=.*", "HIWORK_COOKIE=$cookieString"
        Write-Host "✅ Đã cập nhật HIWORK_COOKIE" -ForegroundColor Green
    } else {
        # Thêm dòng mới vào cuối file
        $content += "`nHIWORK_COOKIE=$cookieString"
        Write-Host "✅ Đã thêm HIWORK_COOKIE mới" -ForegroundColor Green
    }
    
    # Ghi lại file
    $content | Set-Content $envFile -NoNewline
    Write-Host "✅ Đã lưu file .env" -ForegroundColor Green
} else {
    Write-Host "❌ Không tìm thấy file .env" -ForegroundColor Red
    Write-Host "Tạo file .env mới..." -ForegroundColor Yellow
    
    # Tạo file .env mới
    $newContent = @"
# Hiwork Cookie
HIWORK_COOKIE=$cookieString
"@
    $newContent | Out-File -FilePath $envFile -Encoding utf8
    Write-Host "✅ Đã tạo file .env mới với cookie" -ForegroundColor Green
}

Write-Host ""
Write-Host "Cookie đã được cập nhật thành công!" -ForegroundColor Cyan

