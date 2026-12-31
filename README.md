# StudyCare

StudyCare giúp học viên Datapot thấy bài cuối khóa của mình có giá trị, rồi đăng được bài trong khoảng 2 phút.
Đây là bản MVP.

| Thành phần | Công nghệ |
| --- | --- |
| Backend | Python 3.11, FastAPI, SQLAlchemy 2, Alembic, Pydantic |
| Cơ sở dữ liệu | PostgreSQL 17 |
| AI | Claude (SDK chính thức) hoặc OpenRouter; bản mẫu offline khi chưa có khóa |
| Frontend | Vue 3, Vue Router, Vite, Nginx |
| Đóng gói | Docker Compose |

## Luồng từ buổi cuối khóa đến lượt đăng tiếp theo

```mermaid
flowchart LR
  A[1. Buổi cuối khóa<br/>bài đã nộp có sẵn] --> B[2. Học viên mở link<br/>trợ giảng gửi, hoặc đăng nhập<br/>chưa có bài thì nộp bằng link]
  B --> C[3. AI tìm điểm mạnh<br/>và tác động]
  C --> D[4. Giảng viên ký<br/>một câu nhận xét]
  C --> E[5. AI viết ba bản<br/>học viên chỉnh và duyệt]
  D -.hiện ngay trên trang học viên.-> E
  E --> F{6. Duyệt theo<br/>mức công ty chọn}
  F -->|công khai| G[Marketing duyệt<br/>lên web Datapot]
  F -->|nội bộ| H[Trang nội bộ công ty]
  G --> I[7. Lượt lưu, lời cảm ơn<br/>về với học viên]
  H --> I
  I --> B
```

- Trang công khai chỉ có bài đã được duyệt. Mọi việc khác nằm sau nút **Đăng nhập**.
- AI bắt đầu phân tích khi học viên mở bài, nên bài không ai xem thì không tốn lượt gọi. Muốn giảng viên có phân tích sẵn
  trước buổi cuối, trợ giảng bấm **Phân tích trước**. Mỗi bản nộp chỉ được phân tích một lần.
- Học viên không phải chờ giảng viên: lời nhận xét được ký lúc nào thì hiện lúc đó.
- Nộp lại được cho tới khi có nhận xét hoặc AI đã viết bài.

## Chạy bằng Docker

Cần Docker có Compose v2.

1. Tạo `.env` từ file mẫu (bỏ qua nếu đã có):

   ```bash
   cp -n .env.example .env
   ```

2. Thay `DB_PASSWORD`, `SECRET_KEY`. Muốn trình diễn bằng tài khoản mẫu thì đặt `DEMO_MODE=true`.
3. Dựng và chạy. API tự chạy `alembic upgrade head` trước khi nhận request:

   ```bash
   docker compose up -d --build --wait
   ```

4. Nạp dữ liệu mẫu, chạy lại nhiều lần không tạo trùng:

   ```bash
   docker compose exec api python -m infra_demo.seed
   ```

| Địa chỉ | Dùng để |
| --- | --- |
| http://localhost:5180 | Câu chuyện học viên: chỉ các bài đã duyệt |
| http://localhost:5180/dang-nhap | Đăng nhập, có hai thẻ: **Học viên** và **Marketing, giảng viên** |
| http://localhost:5180/hoc-vien | Trang của học viên: nộp bài, xem phân tích, duyệt bài AI viết |
| http://localhost:8010/docs | Tài liệu API |

### Nối AI thật

Chưa có khóa thì ứng dụng ghép bài từ các câu có sẵn và hiện dải báo "Đang chạy bản mẫu". Để dùng Claude, điền
`ANTHROPIC_API_KEY` trong `.env` rồi chạy lại `docker compose up -d`. Dùng OpenRouter thì điền `OPENROUTER_API_KEY`.

- Model mặc định là `claude-opus-5-6`, đổi bằng `CLAUDE_MODEL`. Model này yêu cầu Anthropic lưu dữ liệu 30 ngày; nếu hợp
  đồng doanh nghiệp đòi không lưu dữ liệu thì phải chọn model khác trước khi chạy.
- Muốn tập trình diễn mà không tốn lượt gọi AI, đặt `AI_PROVIDER=offline` trong `.env` rồi chạy lại `docker compose up -d`.
- Khi bộ lọc an toàn của Claude từ chối, server tự chuyển sang model dự phòng (`fallbacks="default"`).

## Kịch bản trình diễn

Ở trang đăng nhập, mục **Vào nhanh để trình diễn** có sẵn mỗi chặng một học viên.

### Học viên: từ link nộp bài tới Marketing

Bấm **Đăng nhập**, chọn **Trịnh Bảo Châu** (chưa nộp bài).

| Bước | Thao tác |
| --- | --- |
| Nộp bài | Đặt tên bài, dán link Google Docs, Slides, Sheets hoặc Drive đang để "Bất kỳ ai có đường liên kết". Không có link thì tải file mẫu `infra_demo/bai_mau/bai-cuoi-khoa-bao-chau.docx` |
| AI phân tích | Màn hình chờ hiện đúng những thông tin đã che trước khi gửi cho AI. Xác nhận câu tác động |
| AI viết bài | Chọn mục đích, giọng văn; gõ hoặc nói điều muốn nhấn mạnh |
| Bạn duyệt | Chạm một đoạn rồi chọn **Ngắn hơn**, **Gần gũi hơn**, **Viết cách khác** hoặc **Bỏ đoạn**; tích đồng ý, bấm **Duyệt và gửi Marketing** |
| Marketing duyệt | Mở tab mới, vào vai Đỗ Hà My, bấm **Duyệt và đăng**, rồi xem bài ở trang công khai |

Muốn cho thấy chốt an toàn: bấm **Tự gõ**, thêm "tăng 250%" hoặc một số điện thoại, rồi thử gửi.

Muốn xem một học viên có hai bài và tự đăng bài tiếp theo: chọn **Nguyễn Thảo Vy**, hoặc mở lời mời của Vy ở lớp `PBI-K28`.

### Cả luồng 7 bước

Mỗi tab trình duyệt giữ một vai riêng, nên mở sẵn bốn tab ở `/dang-nhap` rồi chọn vai.

| Bước | Vai | Thao tác |
| --- | --- | --- |
| 1 | Trợ giảng | Mở lớp `PBI-K28`: ai đã nộp, đã mở link, đã đăng đều hiện trên một bảng |
| 2 | Trợ giảng, học viên | Bấm **Sao chép lời mời** của Nguyễn Ngọc Lan, mở link trong tin nhắn ở tab mới: bài đã có sẵn |
| 3 | Học viên | AI tự phân tích. Xem điểm mạnh, xác nhận tác động |
| 4 | Giảng viên | Ký nhận xét cho Lan; câu đó hiện trên trang của Lan sau vài giây. Bấm **Chiếu lời nhận xét** để đọc trước lớp |
| 5 | Học viên | Để AI viết bài, chỉnh, rồi bấm **Duyệt và gửi Marketing** |
| 6 | Marketing | Bấm **Duyệt và đăng**, xem bài hiện ở trang công khai |
| 7 | Người đọc, học viên | Lưu bài và gửi lời cảm ơn, rồi tải lại trang của Lan |

Lớp doanh nghiệp `MP-PBI-01` chưa chọn mức chia sẻ, nên học viên chưa đăng được. Vào vai Nhân sự của Bán lẻ Minh Phát để
chọn mức rồi làm lại các bước trên. Lớp `AB-XLS-02` của Dược phẩm An Bình đã có bài ở trang nội bộ.

Đưa dữ liệu mẫu về ban đầu (**xóa toàn bộ cơ sở dữ liệu trên máy**):

```bash
docker compose down -v && docker compose up -d --wait && docker compose exec api python -m infra_demo.seed
```

## Dùng với tài khoản thật

Đặt `DEMO_MODE=false`: khi đó mục **Vào nhanh để trình diễn** biến mất. Học viên vào bằng link hoặc bằng email và mã trong
tin nhắn của trợ giảng, không cần tạo tài khoản. Nhân sự vào bằng mã truy cập, tạo
bằng dòng lệnh; mã chỉ in ra một lần và hệ thống chỉ giữ bản băm:

```bash
docker compose exec api python -m app.db.create_account staff --role marketing --name "Tên nhân sự"
```

## Chốt an toàn

Các luật nằm ở server, giao diện chỉ hiển thị lại.

| Luật | Nơi thực hiện |
| --- | --- |
| Tên, công ty, số tiền, liên hệ, mã định danh được che **trước khi** gửi cho AI | `app/services/masking.py` |
| Mọi con số trong bài phải có trong bài gốc hoặc do học viên xác nhận | `app/services/verification.py` |
| Điểm mạnh và tác động phải kèm đoạn trích nguyên văn, không có thì bỏ | `app/services/insights.py` |
| Chưa có đồng ý của học viên hoặc công ty thì không đăng; kiểm tra lại lần nữa lúc duyệt | `app/services/publishing.py` |
| Công ty hạ mức chia sẻ thì bài không còn hợp mức được rút ngay | `app/services/publishing.py` |
| Link nộp bài chỉ được mở nếu trỏ tới Google Docs, Slides, Sheets, Drive, kể cả khi bị chuyển hướng | `app/services/links.py` |
| Mã trong link học viên và link nội bộ nằm sau dấu `#`, không lọt vào log máy chủ | `frontend/src/session.js` |

Bộ che dùng luật và danh sách từ của công ty, nên vẫn có thể sót tên lạ. Vì vậy người duyệt vẫn là chốt cuối.

## Phát triển

```bash
python3.11 -m venv venv && venv/bin/pip install -r requirements-dev.txt
```

```bash
docker compose up -d --wait db && venv/bin/alembic upgrade head && venv/bin/uvicorn app.main:app --reload --port 8010
```

```bash
cd frontend && npm ci && npm run dev
```

Giao diện chạy ở http://localhost:5181 và chuyển `/gateway/` tới API cổng 8010 (dừng container `api` trước nếu đang chạy).

### Kiểm tra

```bash
venv/bin/python -m pytest -q
```

```bash
cd frontend && npm test && npm run build
```

Mặc định pytest dùng SQLite tạm. Đặt `TEST_DATABASE_URL` tới một database PostgreSQL **trống, dành riêng cho test** để
chạy trên PostgreSQL. Test không gọi AI thật.

## Cấu trúc thư mục

```text
app/
  api/        Endpoint theo vai trò
  core/       Cấu hình, lỗi, phân quyền
  crud/       Truy vấn dùng chung
  db/         Kết nối, model nền, lệnh tạo tài khoản
  models/     Mỗi bảng chính một file
  schema/     Dữ liệu vào và ra của API
  services/   Nghiệp vụ; ai/ chứa prompt và các nhà cung cấp AI
migration/    Alembic
infra_demo/   Dữ liệu mẫu, tách khỏi ứng dụng
frontend/     Vue 3, Nginx
tests/
```

Migration và cách thêm bảng: [docs/database-migrations.md](docs/database-migrations.md).

## Chưa có trong MVP

- Đọc link SharePoint, OneDrive, Power BI (hiện nhận link Google, file hoặc nội dung dán), và đăng nhập chung với web Datapot.
- Gửi email, Zalo tự động: trợ giảng sao chép tin nhắn soạn sẵn.
- Đăng thẳng lên LinkedIn, Facebook: một nút sao chép bài và mở trang, học viên tự dán.
- Azure OpenAI: thêm một lớp có hàm `generate` cạnh `app/services/ai/claude.py`.
