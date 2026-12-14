# SkinPulse Radar

Trang web tổng hợp tin tức chăm sóc da chuyên sâu & thẩm mỹ (Quốc tế + Việt Nam) cập nhật hằng ngày, thiết kế riêng cho nhân viên marketing sản xuất video ngắn (TikTok, Reels, YouTube Shorts).

## 1. Chạy trên máy Mac (Local)

Nhấp đúp vào `Mo_SkinPulse.command` trong Finder, hoặc chạy trong Terminal:

```bash
cd /Users/kimnghi/.gemini/antigravity/scratch/skinpulse-radar
python3 server.py
```

Mở trình duyệt tại: `http://127.0.0.1:8765`

## 2. Xuất lên mạng thành link web công khai (Render / Railway)

Dự án đã cấu hình sẵn `render.yaml`, `Procfile`, `railway.json` và `requirements.txt` (không cần cài thêm thư viện).

### Cách A: Deploy miễn phí lên Render (khuyên dùng)
1. Tạo một repository mới trên **GitHub** (ví dụ `skinpulse-radar`) và đẩy mã nguồn trong thư mục này lên.
2. Đăng nhập [render.com](https://render.com) → chọn **New +** → **Blueprint** (hoặc **Web Service**).
3. Kết nối repository GitHub vừa tạo. Render sẽ tự đọc `render.yaml` (`python3 server.py`, múi giờ `Asia/Ho_Chi_Minh`).
4. Bấm **Apply / Create Web Service** → sau khoảng 1 phút bạn sẽ nhận được đường link dạng `https://skinpulse-radar.onrender.com` để gửi cho cả team.

### Cách B: Deploy lên Railway
1. Đăng nhập [railway.com](https://railway.com) → **New Project** → **Deploy from GitHub repo**.
2. Chọn repo `skinpulse-radar` (Railway tự đọc `railway.json` & `Procfile`).
3. Vào tab **Settings → Variables** thêm `TZ=Asia/Ho_Chi_Minh`, rồi bấm **Generate Domain** để lấy link `https://...`.

> **Lưu ý khi dùng gói miễn phí:** Trên gói Free của Render, nếu 15 phút không có người truy cập, server sẽ tạm ngủ và dữ liệu cache trong `data/` sẽ tự động được kéo mới lại khi có người mở link lần kế tiếp. Nếu muốn giữ lâu dài danh sách *Kho Ý Tưởng Video* trên cloud mà không bị reset khi redeploy, có thể gắn thêm Persistent Volume vào biến môi trường `DATA_DIR`.

## 3. Chạy kiểm thử

```bash
python3 -m unittest discover -s tests -v
```
