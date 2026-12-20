# PhysicStart Web v4

Ứng dụng WSGI dùng Python 3.10 trở lên và SQLite. Không cần cài gói qua pip, tải mô hình hay đặt API key. Trang quản trị ở `/admin`. Gia sư Newton gửi tin qua `POST /chat`.

- [Hướng dẫn nâng cấp an toàn, tạo Admin và sử dụng](Huong-dan-PhysicStart-v4.md)
- [Kết quả kiểm thử, hiệu năng và giới hạn](Kiem-thu-PhysicStart-v4.md)
- [Trắc nghiệm](samples/mc.csv) · [Đúng sai](samples/tf.csv) · [Trả lời ngắn](samples/short.csv)

**Đang dùng v3?** Sao lưu dữ liệu trước khi khởi động v4. Không chạy WSGI v3 và v4 cùng lúc trên một thư mục dữ liệu. Bản sao lưu chứa thông tin riêng tư. Giữ tệp này ngoài kho Git và thư mục web.

## Sơ đồ mã nguồn

| Tệp | Trách nhiệm |
|---|---|
| webapp.py, access.py | WSGI, xác thực, quyền, CSRF, giới hạn, ký thông tin đề |
| storage.py, manage.py | SQLite, đổi lược đồ, số liệu, phân quyền Bash, sao lưu và khôi phục |
| catalog.py, csvbank.py | Lưu nháp, phiên bản câu, xuất bản, đọc và ghi CSV |
| content.py, glossary.py, knowledge.py | Nội dung ban đầu cho một cơ sở dữ liệu mới hoặc cho lần nâng từ v3 |
| admin.py, lessons.py | Trang quản trị và giao diện học sinh |
| variants.py | Bộ số liệu theo seed, thay biến theo danh sách cố định, đảo lựa chọn và chấm bài |
| chat.py, newton.py | Hội thoại, giới hạn, chuyển ý định, hỗ trợ đúng phiên bản đề |
| retrieval.py, physics.py | Chỉ mục tra cứu, so khớp gần đúng, phép tính và kiểm tra đơn vị |
| drawings.py, theme.css, ink.woff, site.js | Hình vẽ, giao diện, phông chữ và tương tác trình duyệt |
| tests/ | Kiểm thử bằng thư viện chuẩn, trong thư mục tạm |

Giao diện trình duyệt dùng HTML/CSS và một tệp JavaScript nhỏ. Mọi quyết định về quyền, xuất bản, tính toán và chấm điểm đều do Python xử lý. Để thêm bộ trả lời khác, giữ giao diện hàm `newton.turn` nhận ngữ cảnh và trả về cặp văn bản, chủ đề. Việc lưu dữ liệu và giới hạn lượt gửi nằm riêng trong `chat.py`. Không gửi dữ liệu học sinh cho dịch vụ ngoài khi chưa có phương án bảo vệ dữ liệu.

## Kiểm thử cục bộ

Chạy trong thư mục có webapp.py. Ba lệnh dưới không cần mạng. Lệnh cuối cần đường dẫn đến mã nguồn v3 tin cậy đã giải nén.

```bash
python3 -B tests/test_web.py
python3 -B tests/bench.py
python3 -B tests/migration.py /duong/dan/den/ma-nguon-v3
```

Tránh đo tải trên tài khoản miễn phí đang phục vụ lớp. Dùng HTTPS cho website vì cookie đăng nhập đặt cờ Secure.
