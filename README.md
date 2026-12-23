# PhysicStart Web v4.6 · Soạn bài và ghi chú

## Cập nhật từ v4.5

1. Trên website v4.5, đăng nhập Admin và vào **Quản trị → Sao lưu**. Tải bản ZIP dữ liệu, giữ kín ở máy cá nhân. Ghi lại mã commit của v4.5 trước khi cập nhật.
2. Giải nén **PhysicStart-Update-v4.5-v4.6.zip**. Trong GitHub, mở thư mục đang chứa webapp.py. Chọn **Add file → Upload files**, đưa cả 15 tệp vừa giải nén vào cùng cấp với webapp.py rồi chọn **Commit changes**. Nếu bạn đã tự sửa một trong các tệp cũ, hãy đối chiếu trước khi thay thế.
3. Trong Bash Console của PythonAnywhere, chuyển tới thư mục kho Git đang được WSGI sử dụng. Chạy lệnh bên dưới.

```bash
git pull --ff-only
```

4. Khi lệnh thành công, vào **Web → Reload**. Nếu quản lý tệp trực tiếp bằng PythonAnywhere Files, tải đủ 15 tệp lên đúng thư mục rồi Reload và bỏ qua thao tác Git.
5. Đăng nhập lại. Vào **Quản trị → Lý thuyết** và mở Bài 8 để kiểm tra. Thử một bài nháp trước khi xuất bản. Nếu còn thấy giao diện cũ, nhấn Ctrl + F5.

Giữ nguyên thư mục dữ liệu, PHYSICSTART_DATA, WSGI và các tài khoản. Không tải SQLite, tệp môi trường hay bản sao lưu lên GitHub. Các bảng bổ sung tự khởi tạo khi mở website và khi tài khoản đọc bài. Không cần chạy lệnh tạo cơ sở dữ liệu mới hay cài thêm thư viện. Không cần bật máy cá nhân sau khi cập nhật.

### Các tệp trong gói cập nhật

| Mục | Tệp |
| --- | --- |
| Thêm mới | texts.py, terms.py, notebook.py, richtext.py, workspace.js, notation.woff |
| Thay thế | admin.py, drawings.py, lessons.py, mindmap.py, storage.py, theory.py, variants.py, webapp.py, theme.css |

Bản đầy đủ còn có hướng dẫn này và mã kiểm thử. Các tệp bai1.md đến bai34.md vẫn là nguồn ban đầu.

## Hướng dẫn cho Admin

- Vào **Quản trị → Lý thuyết** và chọn lớp 10, 11 hoặc 12. Bấm **+ Thêm lý thuyết** để tạo bài, chọn số bài chưa dùng và chương rồi điền tên. Để thay nội dung bài có sẵn, chọn **Sửa** hoặc dùng **Sửa lý thuyết** trên trang đọc.
- Dùng **Tiêu đề mục** để đưa dòng đang chọn vào mục lục tự động. **Đoạn** đưa dòng về văn bản thường. Thanh công cụ có in đậm, in nghiêng, gạch chân, gạch ngang chữ, chỉ số dưới và trên, màu chữ, tô nền, ảnh, hoàn tác và làm lại. Văn bản dán từ ứng dụng khác được chuyển thành chữ thuần để tránh lỗi phông. Hãy áp dụng định dạng ngay trong trình soạn.
- Để tạo chú thích, chọn từ, bấm **U**, nhấn chuột phải trên phần đã gạch chân, điền nghĩa rồi **Lưu giải nghĩa**. Trên điện thoại, có thể chọn từ và bấm **Giải nghĩa**. Nhấn lại chuột phải để sửa hoặc bỏ lời giải nghĩa. Sau đó lưu bài.
- **Xem trước** chỉ để kiểm tra. **Lưu nháp** giữ riêng bản đang sửa. **Xuất bản** thay nội dung đang hiển thị. Với 34 bài gốc, **Dùng bản gốc** đưa trang học về nội dung có sẵn, còn bản biên soạn vẫn nằm trong quản trị. Với bài thêm mới, **Ẩn** để gỡ khỏi danh sách và xuất bản lại khi cần.
- Lớp 11 và 12 vẫn hiển thị thông báo ở chương chưa có bài. Sơ đồ tư duy cuối lớp 10 tổng kết 34 bài gốc. Bài thêm mới không tự tạo nhánh trên sơ đồ.
- Trong **Quản trị → Câu hỏi**, chọn **+ Thêm mới** hoặc **Sửa**. Dùng **+ Ảnh** ở đề bài, đáp án đúng, phương án sai, gợi ý hoặc lời giải. Ảnh đi cùng phương án khi đảo đáp án. Mỗi phương án cần một nhãn chữ hoặc số riêng. Dùng dấu ~ để tách các phương án trong cùng ô. Không tách định dạng ở giữa một biến số như {a}. Trả lời ngắn vẫn chấm bằng chữ hoặc số.
- Khu **Bài học luyện tập** vẫn dùng để quản lý nhóm bài cho câu hỏi. Khu này tách biệt với sách trong **Lý thuyết**. Luyện tập, Lộ trình học và Gợi ý bài tập của học sinh tiếp tục hiển thị “Nội dung đang cập nhật”. Admin vẫn xem trước câu hỏi có hình.
- Tệp ảnh đầu vào dùng PNG, JPEG hoặc WebP tối đa 12 MiB và 40 triệu điểm ảnh. Trình duyệt chuyển ảnh thành PNG, tối đa 1.440 px mỗi cạnh và 480 KiB mỗi ảnh. Nếu chữ trong ảnh nhỏ, hãy cắt ảnh trước khi chèn. Bấm ảnh trong khung soạn để sửa mô tả hoặc gỡ. Mỗi ô có thể dùng tối đa 24 ảnh khác nhau.
- Ảnh được lưu cùng SQLite trong bản sao lưu, không phụ thuộc liên kết ngoài. Kho ảnh có giới hạn 128 MiB để dành chỗ cho dữ liệu khác. Theo dõi cả dung lượng tài khoản PythonAnywhere. Ảnh tải lên nhưng chưa gắn với bản lưu có thể được dọn sau 24 giờ. Hãy lưu nháp trước khi rời trang. CSV giữ văn bản thuần, không chứa định dạng và ảnh.

## Hướng dẫn cho học sinh

1. Mở một bài trong **Lý thuyết**. Chạm hoặc bấm vào từ gạch chân nét đứt để đọc nghĩa. Bấm **Đã hiểu** để đóng.
2. Bôi chọn chữ bằng chuột hoặc nhấn giữ rồi kéo vùng chọn trên điện thoại. Chọn màu vàng, xanh lá, xanh dương, hồng hoặc tím để lưu ngay. Chọn **+ Ghi chú** để viết kèm lời nhắc. Có thể chọn **Bỏ màu** nếu chỉ muốn ghi chú.
3. Bấm vào đoạn đã đánh dấu để đổi màu, sửa hoặc xóa. Nếu ghi chú nằm trên từ có định nghĩa, chọn mục muốn mở. Mục **Ghi chú của mình** ở đầu bài có nút **Tới đoạn**.
4. Ghi chú lưu theo tài khoản, lớp và số bài. Cần kết nối mạng để lưu. Mỗi bài có tối đa 150 đánh dấu cho mỗi tài khoản. Mỗi vùng chọn tối đa 1.200 ký tự và mỗi ghi chú tối đa 1.500 ký tự. Khi văn bản thay đổi, hệ thống tìm lại đoạn trích. Nếu không thể xác định duy nhất, nội dung ghi chú vẫn còn trong danh sách.
5. Người khác không thấy các ghi chú này trên trang học. Bản sao lưu hệ thống chứa cả dữ liệu cá nhân, nên Admin cần giữ bản sao ở nơi riêng tư.

## Kiểm thử và khôi phục

Trong thư mục mã nguồn đầy đủ, có thể chạy các bài kiểm thử sau trên máy phát triển. Các bài kiểm thử dùng thư mục SQLite tạm.

```bash
python3 -B tests/test_web.py
python3 -B tests/test_study.py
python3 -B tests/upgrade46.py /duong/dan/den/thu-muc-v4.5
node tests/test_map.cjs
```

Đã kiểm tra 34 bài, bảng SI, phân quyền và CSRF, nháp và xuất bản, ẩn và trở về bản gốc, ảnh, câu hỏi đảo phương án, chấm điểm, ghi chú riêng, đổi thiết bị bằng phiên đăng nhập khác, cập nhật văn bản, nâng cấp và khôi phục dữ liệu thử. Thử thao tác giao diện trên trình duyệt Chromium nhúng với kích thước máy tính và điện thoại. Các thao tác mạng trong phép thử giao diện dùng phản hồi mô phỏng. Đường dẫn máy chủ được thử riêng qua WSGI. Chưa kiểm tra trên điện thoại vật lý hay tài khoản PythonAnywhere đang chạy.

Khi cần quay về v4.5, lưu một bản sao dữ liệu mới trước. Đưa mã về commit đã ghi, kiểm tra các tệp đã trở về đúng bản v4.5 rồi Reload. Bản v4.5 không hiển thị các bảng mới. Đừng xóa chúng. Nếu phải phục hồi SQLite, dùng thư mục mới chưa tồn tại và giữ nguyên thư mục cũ.

```bash
python3 manage.py restore /duong/dan/backup.zip /duong/dan/thu-muc-khoi-phuc-moi
```

Kiểm tra bản sao, trỏ PHYSICSTART_DATA trong cấu hình WSGI sang thư mục mới rồi Reload. Khôi phục bản cũ sẽ bỏ qua các thay đổi sau thời điểm sao lưu.

Phông notation.woff là một tập con của DejaVu Sans cho ký hiệu khoa học. Thông báo bản quyền và giấy phép được giữ trong bảng tên của phông.
