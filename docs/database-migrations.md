# Cấu hình PostgreSQL và chạy migration

## Chạy bằng Docker Compose

`docker compose up` chờ PostgreSQL sẵn sàng, chạy `alembic upgrade head`, rồi mới mở API. Nếu migration lỗi thì API không
khởi động. Dữ liệu nằm trong volume `studycare_pgdata`; `docker compose down` giữ lại, `docker compose down -v` xóa hết.

## Chạy Alembic từ máy host

Alembic đọc `DB_*` trong `.env`, cổng mặc định là 55433:

```bash
docker compose up -d --wait db
```

```bash
venv/bin/alembic upgrade head
```

Xem phiên bản hiện tại và kiểm tra model có lệch với database không:

```bash
venv/bin/alembic current && venv/bin/alembic check
```

## Tạo migration khi thay đổi model

1. Sửa hoặc thêm model trong `app/models/`. Model mới phải được import trong `app/models/__init__.py`.
2. Sinh migration với mã số kế tiếp:

   ```bash
   venv/bin/alembic revision --autogenerate --rev-id 0002 -m "add teams channel"
   ```

3. Đọc lại file vừa sinh. Alembic không nhận ra đổi tên cột (nó thấy thành xóa rồi thêm) và không tự chuyển dữ liệu cũ.
4. Thử cả hai chiều trên database trống:

   ```bash
   venv/bin/alembic upgrade head && venv/bin/alembic downgrade -1 && venv/bin/alembic upgrade head
   ```

Không sửa migration đã chạy ở nơi khác; hãy tạo bản mới.

## Quan hệ giữa các bảng

```mermaid
erDiagram
  companies |o--o{ classes : "đặt lớp"
  companies |o--o{ staff_members : ""
  staff_members ||--o{ classes : "giảng dạy"
  classes ||--o{ projects : ""
  students ||--o{ projects : ""
  projects ||--o| insights : "AI tìm giá trị"
  projects ||--o| praises : "giảng viên ký"
  projects ||--o| share_links : "link học viên"
  projects ||--o| posts : ""
  posts ||--o{ post_versions : "mỗi nơi đăng một bản"
  posts ||--o{ reviews : ""
  posts ||--o{ reactions : "lưu, cảm ơn"
```

## Soft delete

Model kế thừa `BaseModel` có `created_at`, `updated_at`, `deleted_at`. Truy vấn qua session tự bỏ các dòng đã xóa mềm.
