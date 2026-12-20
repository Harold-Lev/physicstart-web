# PhysicStart Web v4.2 · Lý thuyết

## Cập nhật từ v4.1 qua GitHub

1. Trong Quản trị → Sao lưu, tải một bản sao riêng tư. Giữ bản mã đang dùng. Bản 4.2 không yêu cầu thay database, cấp quyền lại hay nhập CSV.
2. Giải nén ZIP. Trong kho GitHub mở đúng thư mục có webapp.py, chọn Add file → Upload files. Thay bốn tệp lessons.py, storage.py, drawings.py, theme.css và thêm năm tệp theory.py, bai1.md, bai2.md, bai3.md, bai4.md. Đặt cả chín tệp cùng cấp với webapp.py. Cập nhật README.md và tests/test_web.py để giữ hướng dẫn và kiểm thử mới. Chọn Commit changes.
3. Trong Bash Console trên PythonAnywhere, mở thư mục Git đang được WSGI dùng. Nếu đường dẫn khác ví dụ dưới đây, thay dòng đầu. Chỉ chạy lệnh git pull trong bản sao được tạo bằng git clone.

```bash
cd ~/physicstart-web-v41
git pull --ff-only && python3 -B -c "from theory import BOOK, read; print([len(read(n)[0]) for n in BOOK])"
```

4. Nếu dùng thư mục giải nén trực tiếp, thay bước 2–3 bằng cách tải chín tệp ứng dụng vào đúng thư mục mã qua Files. Giữ nguyên WSGI và PHYSICSTART_DATA. Chạy lệnh kiểm tra Python ở trên sau khi chuyển đến thư mục mã.
5. Khi thấy [4, 3, 4, 4], vào Web → Reload. Đăng nhập rồi chọn Lý thuyết. Thử bấm Gợi ý bài tập ở cuối mỗi bài. Học sinh không cần tải gì về. Có thể bật hoặc tắt mục Lý thuyết trong Quản trị → Cấu hình.

Bản này kế thừa chế độ tạm dừng bài tập từ v4.1. Nếu nâng trực tiếp từ v4.0, cơ chế của v4.1 sẽ chuyển đề cũ vào Thùng rác một lần. Với dữ liệu đã chạy v4.1, các đề nhập sau lần chuyển đó được giữ nguyên.

## Nội dung và cách sửa

- Chương I gồm Bài 1 đến 3. Chương II có Bài 4. Các bài lấy từ tài liệu bạn cung cấp. Đã bỏ dòng xuất bảng, tiêu đề lặp và khôi phục ký hiệu công thức bị dính chữ. Ví dụ tốc độ ở Bài 3 giữ cách làm tròn trung gian của tài liệu.
- Sửa trực tiếp tệp baiN.md tương ứng rồi Reload. Phần này đọc từ tệp, tách khỏi trường lý thuyết trong ngân hàng bài tập cũ. Bài 4 chưa tạo bài tập trong SQLite.
- Mỗi dòng là một đoạn. Dùng ## cho mục chính, ### cho mục nhỏ, dấu gạch ngang cho danh sách, hai dấu sao cho chữ đậm, một dấu sao cho chữ nghiêng. Dòng bắt đầu bằng dấu bằng và một khoảng trắng hiển thị như công thức. Bảng dùng dấu gạch đứng phân cột và hàng gạch ngang dưới tiêu đề. Không sử dụng HTML hoặc LaTeX thô.
- Khi thêm bài, bổ sung số bài, chương, tiêu đề và biểu tượng trong BOOK của theory.py, đặt tệp baiN.md cùng thư mục. Mục lục và đường dẫn được tạo theo số bài.
- Trong thời gian tạm dừng, nút cuối bài mở thông báo kèm đường quay lại đúng bài. Khi cơ cấu bài tập hoàn tất, đối chiếu số bài với mã bài trong SQLite trước khi mở lại. Hàm view trong theory.py là nơi đặt liên kết bài tập.
- Chạy python3 -B tests/test_web.py trong thư mục mã để kiểm tra với dữ liệu tạm.
