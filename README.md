# PhysicStart Web v4.1 · Tạm dừng bài tập

Bản này dùng cho website đã chạy v4. Lộ trình học, Luyện tập và Tìm bài hiển thị “Nội dung đang cập nhật”. Các đường dẫn cũ, lượt nộp cũ và yêu cầu Newton tra đề cũng được chặn. Phòng thí nghiệm và hỏi đáp kiến thức vẫn mở. Lịch sử hội thoại trước đây vẫn giữ nguyên và có thể có trích dẫn đề cũ.

## Dữ liệu

Cài mới sẽ có 0 câu hỏi. Khi nâng cấp, lần mở cơ sở dữ liệu đầu tiên sẽ chuyển **tất cả câu hỏi hiện có**, kể cả bản nháp và câu nhập thêm, vào Quản trị → Câu hỏi → Thùng rác. Hệ thống giữ các bài học làm khung để nhập CSV, các phiên bản đề, kết quả, tài khoản, quyền và lịch sử. Admin vẫn có thể khôi phục câu hỏi. Các mã cũ được giữ riêng để tránh gán tiến độ cũ cho đề mới.

Quản trị → Nhập và xuất CSV vẫn hoạt động. Có thể nhập lại CSV cũ sau khi đã chuyển câu cũ vào Thùng rác. Các câu mới nhập sẽ không bị xóa khi Reload. Kể cả khi Admin xuất bản, học sinh vẫn thấy thông báo trong thời gian tạm dừng. Các mẫu trong samples chỉ dùng để nhập thử.

## Cách cập nhật PythonAnywhere từ v4

1. Đăng nhập quyền Admin ở v4. Chọn Quản trị → Sao lưu và tải bản sao về nơi riêng tư. Giữ lại mã và cấu hình WSGI cũ. Cập nhật khi ít người dùng.
2. Trong Files, tải ZIP mới lên thư mục chính. Vào Consoles → Bash và chạy khối dưới. Dùng phiên bản Python giống WSGI, từ 3.10 trở lên. Nếu đường dẫn PHYSICSTART_DATA của v4 khác mặc định, thay đường dẫn bên dưới cho đúng. Nếu không tìm thấy accounts.sqlite3, dừng để kiểm tra.

```bash
cd ~
export PHYSICSTART_DATA="$HOME/physicstart-data"
ls -lh "$PHYSICSTART_DATA/accounts.sqlite3"
mkdir physicstart-web-v41 && python3 -m zipfile -e PhysicStart-Web-v4.1.zip physicstart-web-v41
```

3. Web → WSGI configuration file. Giữ nguyên PHYSICSTART_DATA và các thiết lập khác. Chỉ đổi đường dẫn thư mục mã từ physicstart-web-v4 (hoặc tên thực tế) thành physicstart-web-v41. Ví dụ nếu dùng cấu hình v4 mặc định, dòng thêm đường dẫn sẽ là

```python
sys.path.insert(0, str(home / "physicstart-web-v41"))
```

4. Save → Reload. Mở trang chủ rồi thử cả hai nút. Kiểm tra Thùng rác trước khi nhập bộ đề mới. Không xóa hoặc tải đè bất kỳ tệp SQLite nào.

Nếu cập nhật qua GitHub, thay 9 tệp ứng dụng cùng lúc trong kho hiện có, gồm admin.py, chat.py, content.py, csvbank.py, knowledge.py, lessons.py, newton.py, storage.py và webapp.py. Cập nhật README.md và thay thư mục tests bằng bản đi kèm. Chạy git pull trong đúng thư mục mã được WSGI sử dụng rồi Reload. Cách GitHub là lựa chọn thay cho bước 2–3 nếu thư mục đang dùng là bản git clone. Không tải dữ liệu lên GitHub.

## Quay lại v4

Để quay về đúng trạng thái trước nâng cấp, sao lưu dữ liệu mới trước. Tải ZIP sao lưu v4 lên thư mục chính, đặt tên truoc-v41.zip rồi chạy lệnh dưới. Thư mục đích phải chưa tồn tại.

```bash
cd ~/physicstart-web-v41
python3 manage.py restore "$HOME/truoc-v41.zip" "$HOME/physicstart-restore-v4"
```

Khôi phục mã v4 và cấu hình WSGI cũ, trỏ PHYSICSTART_DATA tới thư mục vừa khôi phục và Reload. Dữ liệu phát sinh sau lúc sao lưu sẽ chỉ có trong bản mới. Để mở lại hệ thống bài tập mới sau tái cơ cấu, kiểm tra kho đề và liên kết mã câu của Newton, đổi EXERCISES_PAUSED trong storage.py thành False và Reload. Bước này không tự khôi phục đề cũ.

## Kiểm thử cục bộ

```bash
python3 -B tests/test_web.py
python3 -B tests/upgrade41.py /duong/dan/den/ma-v4-goc
```

Đã thử với dữ liệu tạm của v4 gồm 180 câu gốc và 1 câu nhập thêm. Cả 181 câu được chuyển vào Thùng rác. Tài khoản, quyền và lượt làm vẫn còn. Đã thử nhập lại CSV và mở lại dữ liệu ba lần. Chưa thực hiện trên website thật.
