# PhysicStart Web v4.4 · Lý thuyết lớp 10, 11 và 12

Từ trang chủ, mở Lý thuyết rồi chọn lớp. Lớp 10 vẫn có đủ 34 bài và phụ lục công thức. Lớp 11 và 12 có bốn nút chương mỗi lớp. Bấm để chuyển đến chương và đánh dấu vị trí. Nội dung của từng chương đang cập nhật.

## Cập nhật từ v4.3 qua GitHub

1. Giải nén gói cập nhật. Trong kho GitHub, mở thư mục có webapp.py. Chọn Add file → Upload files. Kéo bốn tệp theory.py, lessons.py, drawings.py, theme.css vào và chọn Commit changes. Không cần xóa file cũ. Bản đầy đủ còn có README.md mới và tests/test_web.py để kiểm thử.
2. Trong Bash Console trên PythonAnywhere, mở thư mục Git hiện được WSGI sử dụng. Chạy lệnh sau.

```bash
git pull --ff-only
```

3. Nếu lệnh thành công, chọn Web → Reload. Mở Lý thuyết và kiểm tra ba nút lớp. Nếu đã triển khai bằng Files thay vì Git, tải bốn tệp lên đúng thư mục ứng dụng rồi Reload. Giữ nguyên cấu hình WSGI và các tệp dữ liệu.

## Phạm vi

- /?p=theory vẫn mở lớp 10. Tham số grade=11 hoặc grade=12 mở danh sách chương của từng lớp. Các tiêu đề nằm trong PREVIEW_CHAPTERS ở theory.py. Để thay đổi tên chương, chỉnh danh sách này rồi Reload.
- Bộ chọn lớp chỉ nằm trong phần Lý thuyết. Lộ trình, luyện tập, Newton, tài khoản và dữ liệu học sinh không thay đổi so với v4.3.
- Tham khảo mục lục [Vật lí 11](https://cm.pek.edu.vn/uploads/pekedu-library/pdfs/bo-sgk-thong-nhat/lop-11/vat-li/687-vat-li-lop-11-ket-noi-tri-thuc.pdf) và [Tài liệu bồi dưỡng Vật lí 12](https://locthanhbaoloc.lamdong.edu.vn/home/uploads/news/2024_08/tai-lieu-boi-duong-su-dung-sgk-vat-li-12-ruot-23.4.2024-1.pdf).
- Để kiểm thử với dữ liệu tạm, trong thư mục mã nguồn đầy đủ, chạy python3 -B tests/test_web.py.
