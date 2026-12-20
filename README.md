# PhysicStart Web v4.3 · Kiến thức trọng tâm Vật lí 10

## Nâng cấp từ v4.2 đã chạy trên PythonAnywhere

1. Vào Quản trị → Sao lưu để giữ bản dự phòng. Bản cập nhật này chỉ thay nội dung và giao diện Lý thuyết. Giữ nguyên WSGI, PHYSICSTART_DATA và toàn bộ tệp SQLite.
2. Giải nén gói cập nhật v4.2 lên v4.3. Trong kho GitHub hiện tại, mở đúng thư mục chứa webapp.py. Chọn Add file → Upload files, kéo nội dung đã giải nén vào đó và chọn Commit changes. Đặt các tệp bai1.md đến bai34.md, congthuc.json và theory.py cùng cấp với webapp.py. Giữ nguyên thư mục tests. Không cần xóa tệp cũ trước.
3. Trong Bash Console trên PythonAnywhere, chuyển đến thư mục Git mà WSGI đang sử dụng. Nếu tên thư mục của bạn khác ví dụ bên dưới, thay đường dẫn cho đúng.

```bash
cd ~/physicstart-web-v41
git pull --ff-only && python3 -B -c "from theory import BOOK,CHAPTERS,read,appendix; print(len(CHAPTERS),len(BOOK),sum(len(read(i)[0]) for i in BOOK),appendix().count('<tr>'))"
```

4. Kết quả đúng là 7 34 118 12. Vào Web → Reload, đăng nhập và mở Lý thuyết. Nếu triển khai bằng Files thay vì Git, tải các tệp đã giải nén vào cùng thư mục mã rồi Reload. Không chạy git pull trong thư mục không liên kết với GitHub.
5. Kiểm tra tìm kiếm bằng “34” và “khoi luong rieng”. Bấm Gợi ý bài tập ở cuối bài sẽ thấy “Nội dung đang cập nhật”. Nút quay lại mở đúng bài. Phụ lục có 11 nhóm công thức và một dòng tiêu đề.

Gói cập nhật chỉ dành cho v4.2 đầy đủ. Gói mã nguồn đầy đủ cũng dùng được để tạo dự án riêng. Khi nâng từ phiên bản cũ hơn v4.1, lưu ý cơ chế của v4.1 sẽ chuyển kho đề cũ vào Thùng rác một lần nếu dữ liệu chưa qua bước này.

## Những gì đã thay đổi

- Nội dung căn cứ trên file “Tổng hợp Kiến thức Trọng tâm Vật lí 10 (Kết nối tri thức)”. Thay 4 bài cũ và bổ sung Bài 5–34. Giữ thứ tự 7 chương. Tách dòng sai số ngẫu nhiên trung bình ở Bài 3 bị dính ký hiệu bảng. Sửa d = s thành |d| = s ở Bài 4 khi nói về độ lớn. Giữ ví dụ, kí hiệu, phân cấp ý và phụ lục. Việc đối chiếu với bản gốc không thay thế thẩm định toàn bộ nội dung chuyên môn.
- Mỗi bài nằm trong một tệp baiN.md. Mục chính bắt đầu bằng ##, ý nhỏ bắt đầu bằng dấu gạch ngang và khoảng trắng, ý con thụt thêm 2 khoảng trắng. Dùng **chữ đậm**, *chữ nghiêng*, dấu gạch dưới cho chỉ số dưới, ví dụ v_tb. Phụ lục nằm trong congthuc.json, mỗi hàng có bốn ô. Chỉnh CHAPTERS và BOOK trong theory.py nếu đổi chương, tiêu đề hoặc thêm bài. Sau khi thay tệp, Reload để xóa bộ nhớ đệm.
- Thêm tìm kiếm riêng theo số bài hoặc tên bài không cần gõ dấu, liên kết nhảy đến từng chương, tra bảng công thức và đơn vị SI. Các nút bài trước, bài sau và gợi ý giữ đúng số bài.
- Phần lý thuyết tiếp tục dùng tệp trên máy chủ. Việc thay tài liệu không thêm câu hỏi, không nhập bài vào kho đề hay thay kho kiến thức riêng của Newton.

## Kiểm thử

Chạy python3 -B tests/test_web.py trong thư mục mã. Đã kiểm tra cục bộ 34 trang bài, 118 mục, 34 trang thông báo, điều hướng, tìm kiếm, bảng công thức, quyền truy cập, đăng nhập và tải CSV khi luyện tập đang tạm dừng. Chưa triển khai trên website thật.
