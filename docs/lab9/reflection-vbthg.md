# H2 — Factor V. Build, release, run

GitHub Actions dùng `Dockerfile` và `Dockerfile.ui` để đóng gói mã nguồn và dependencies thành hai image, gắn tag theo SHA của commit được kiểm tra. Khi chạy bằng Docker Compose, API nhận cấu hình từ `.env` và lưu SQLite vào volume `assistant-data`, nên có thể đổi cấu hình hoặc khởi động lại container từ image có sẵn mà không phải build lại.
