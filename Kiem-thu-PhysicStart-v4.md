# PhysicStart Web v4 · Báo cáo kiểm thử

**Kết quả** — 19/19 nhóm kiểm thử tự động đạt. Đã kiểm tra riêng việc nâng cấp, khôi phục và đo 1.060 yêu cầu sau khi tạo tài khoản thử. Các phép thử chạy cục bộ trên thư mục tạm. Chưa triển khai bản v4 trên PythonAnywhere và chưa truy cập dữ liệu thật của học sinh.

## 1. Tài khoản, nội dung và Gia sư Newton

| Hạng mục | Kết quả quan sát |
|---|---|
| Đăng ký, đăng nhập và đăng xuất | Tài khoản mới luôn là Student, kể cả khi biểu mẫu gửi thêm yêu cầu quyền Admin. Sau đăng xuất, dùng lại cookie cũ không mở được trang học. |
| Đổi thiết bị | Hai trình khách WSGI dùng cookie riêng. Sau khi trình khách thứ nhất làm một câu, hỏi Newton và đăng xuất, trình khách thứ hai đăng nhập cùng tài khoản và thấy 1/60, đúng đề, kết quả, lịch sử và ngữ cảnh hỏi tiếp. |
| Phân quyền | Khách và học sinh nhận HTTP 403 khi vào /admin. Kiểm tra cả gửi lệnh quản trị trực tiếp và gửi sai CSRF. Chỉ Admin thấy liên kết Quản trị. Chặn khóa, xóa và hạ quyền Admin cuối cùng. |
| Phiên và mật khẩu | Đã thử khóa, mở khóa, đặt lại mật khẩu và buộc đổi mật khẩu tạm thời. Khóa hoặc đặt lại làm phiên cũ mất hiệu lực. Kiểm tra các cờ Secure, HttpOnly và SameSite trên cookie. |
| Quản lý nội dung | Tạo bài, lưu nháp, xem trước, xuất bản, sửa, ẩn, xóa mềm và khôi phục. Bản nháp không thay đổi bản công khai. Chỉnh câu hỏi không đổi mã, lượt cũ vẫn dùng nội dung đã nộp. |
| Quản lý website | Mở từng mục quản trị. Đã thử thông báo, khóa tính năng học, tắt Newton, tắt nhóm tính tốc độ và bật bảo trì. Admin vẫn vào được khi bảo trì. |
| Ba mẫu CSV | Tải mẫu từ ứng dụng, xem trước, nhập rồi xuất theo bộ lọc. Từ chối thay đổi sau khi xem trước, nhập lặp, sai tiêu đề, biến lạ và phương án có thể bị trùng khi thay số. |
| 180 câu gốc | Đã mở và nộp đúng 60 câu mỗi bài, gồm 20 trắc nghiệm, 20 đúng sai và 20 trả lời ngắn. Kiểm tra gợi ý của cả 60 câu ngắn, tìm mã rút gọn, đảo đáp án, số ngẫu nhiên và chú thích sau 3 lần sai. |
| Gửi trùng | Gửi lại cùng một biểu mẫu 8 lần qua 4 luồng. Tất cả nhận cùng địa chỉ kết quả, đúng một lượt được ghi vào tiến độ và thống kê. |
| Hội thoại | Thử câu tiếng Việt có dấu, không dấu, viết tắt, lỗi gõ và hỏi nối tiếp. Đã thử chuỗi sai số tuyệt đối → ví dụ → giải thích dễ hiểu → kiểm tra 0,1 cm → sai số tương đối → công thức. Câu ngoài phạm vi nhận yêu cầu làm rõ. |
| Đúng phiên bản đề | Kiểm tra nút Hỏi Newton trước và sau nộp, thứ tự các phương án, đáp án đã chọn, số liệu của đề và tình huống nhập riêng mã. Sửa số liệu trong biểu mẫu bị từ chối. Học sinh khác không đọc được lượt làm hay lịch sử tương ứng. |
| Đối chiếu đề dán vào chat | 180 đề × 3 giá trị khởi tạo ngẫu nhiên. Cả 540 trường hợp khớp đáp án và lời giải khi dán nguyên văn phần đề. Không dùng kết quả này để suy ra độ chính xác với đề do học sinh tự viết. |
| Kho kiến thức | Có 38 mục biên soạn sẵn, lần lượt 10, 11 và 17 mục cho Bài 1–3. Kiểm tra nhận diện tên, thêm từ đồng nghĩa, ẩn bản nháp, nhận bản xuất bản ngay và ngừng dùng mục bị xóa. Thử trường hợp có tên, email, số điện thoại trong câu chưa biết. |
| Tính toán | Dấu chấm và dấu phẩy thập phân, trung bình, độ lệch từng lần, độ lệch trung bình, sai số dụng cụ, sai số tỉ đối và ghi kết quả. Thử thiếu dữ kiện, bổ sung lượt sau, mẫu số bằng 0, sai đơn vị và một số dạng tốc độ, thời gian, quãng đường. |
| Giới hạn | Tin thứ 11 trong một phút nhận HTTP 429. Tạo cuộc trò chuyện mới hay xóa lịch sử không đặt lại hạn mức. Đã thử giữ tối đa 50 cặp hỏi đáp rồi hạ xuống 2 cặp, giảm giới hạn ký tự và phát hiện thẻ đang dùng cuộc trò chuyện cũ. |
| Giao diện | Đã duyệt 198 liên kết qua WSGI và phân tích HTML. Kiểm tra cú pháp JavaScript và mô phỏng Enter, Shift + Enter, gợi ý nhanh, cập nhật hội thoại, CSRF, cuộn và hủy xác nhận với Node. Chưa kiểm tra bố cục trực quan và thao tác trên thiết bị thật. |

## 2. Nâng cấp, sao lưu và khôi phục

Dùng mã nguồn v3 gốc để tạo ba tài khoản, mỗi tài khoản có 60 lượt làm đúng và một cặp hỏi đáp. Tạo một phiên đăng nhập v3 còn hạn. Lấy bản sao trước nâng cấp, so sánh dữ liệu gốc và chạy lại quy trình nâng cấp ba lần.

- Vẫn có 3 tài khoản, 180 câu với 180 phiên bản ban đầu và 180 lượt làm đúng. Các trường tên, ID, salt, mật khẩu đã băm, số liệu ngẫu nhiên, token, đáp án và kết quả giữ nguyên.
- Phiên v3 còn hạn xem được kết quả và lịch sử. Một phiên mới đăng nhập thành công bằng mật khẩu do v3 tạo. Đối chiếu riêng 540 lần sinh đề giữa hai phiên bản, gồm cả thứ tự lựa chọn và phản hồi sai.
- Đã thử lệnh Bash sao lưu, nâng cấp, cấp quyền và khôi phục. Đã kiểm tra lệnh sao lưu từ chối ghi đè tệp cũ. Khôi phục v3 vào thư mục mới cho các bản ghi giống bản gốc. Bản sao v4 từ Admin cũng khôi phục được. Lệnh khôi phục từ chối thư mục đã tồn tại.

## 3. Thời gian và dung lượng đo được

CPython 3.12.16, Linux x86_64. Đo tuần tự qua WSGI trong môi trường kiểm thử, dùng ổ đĩa cục bộ. Không tính đường truyền, HTTPS, thời gian dựng trang của trình duyệt hay hàng đợi trên PythonAnywhere.

| Thao tác | Số mẫu | Trung vị (ms) | P95 (ms) | Lớn nhất (ms) |
|---|---:|---:|---:|---:|
| Đăng ký và mở trang chủ | 21 | 95.03 | 129.71 | 137.08 |
| Trang chủ | 200 | 0.67 | 0.87 | 1.08 |
| Mở câu | 200 | 0.64 | 0.87 | 1.83 |
| Chấm và lưu | 200 | 0.77 | 0.96 | 1.42 |
| Hiển thị lời giải | 200 | 0.72 | 0.95 | 1.18 |
| Tổng quan quản trị | 100 | 1.03 | 1.24 | 2.24 |
| Gửi tin Newton | 160 | 0.95 | 1.97 | 12.81 |

Lượt đo chính gồm 1060 yêu cầu sau khi tạo 21 tài khoản. Đăng ký đo riêng, mỗi mẫu gồm mở biểu mẫu, gửi biểu mẫu và mở trang chủ. P95 là thời gian mà 95% mẫu không vượt quá.

SQLite khi mới khởi tạo chiếm 446,464 byte. Sau 1 quản trị viên, 20 học sinh, 200 lượt làm (160 đúng), 160 lượt hỏi và 100 lần mở tổng quan, dữ liệu chiếm 962,560 byte (0.92 MiB). Dung lượng thực còn tùy nội dung, lịch sử và tệp khác trên tài khoản.

Thời gian xử lý đăng ký cao hơn do phải băm mật khẩu. Bảng trên đo từng yêu cầu tuần tự với dữ liệu nhỏ. Khi cả lớp vào cùng lúc, một web worker có thể tạo hàng đợi. Dữ liệu điểm được cộng vào bảng tổng hợp ngay khi nộp. Trang tổng quan đọc bảng này và kiểm tra kích thước tệp. Việc đọc lại nhật ký của từng học sinh chỉ cần khi tổng hợp dữ liệu cũ lần đầu.

## 4. Giới hạn cần biết

- **Dữ liệu v3** không ghi ngày làm bài. Lượt làm cũ và các lượt hỏi còn trong lịch sử v3 được tính vào tổng. Biểu đồ và các mốc ngày, 7 ngày, 30 ngày chỉ có dữ kiện từ v4.
- **Newton** dùng quy tắc, chỉ mục và công thức đã lập trình. Trọng tâm là Bài 1–3. Câu diễn đạt khác xa ví dụ, đề mở, dữ liệu nhiều đơn vị hoặc sai chính tả nặng có thể bị hiểu nhầm. Hãy dùng các số đo cùng đơn vị, tối đa 20 giá trị, ngăn cách bằng dấu chấm phẩy. Muốn tự tính thêm dạng mới cần bổ sung thuật toán và kiểm thử trong Python.
- **Đề ngẫu nhiên** có thể có cùng nội dung và thứ tự đáp án khác nhau. Chọn Hỏi Newton ngay trên đề hoặc kết quả để giữ thứ tự. Gõ riêng mã sẽ hiển thị tối đa 5 lượt gần nhất của câu đó hoặc tùy chọn tạo ví dụ mới.
- **Quyền riêng tư** được ưu tiên trong mục Câu cần bổ sung. Chỉ lưu cụm từ học tập được lọc cho mục này nên một số câu gộp thành “Nội dung khác”. Mỗi tài khoản vẫn có lịch sử riêng. ZIP sao lưu chứa dữ liệu cá nhân và cần cất giữ riêng tư.
- **Dung lượng** hiển thị cho Admin chỉ tính tệp SQLite và tệp nhật ký liên quan. Cần tính riêng mã, tệp ZIP, bản sao tạm, nhật ký máy chủ và các dự án khác. Giới hạn mặc định là 100 tin mỗi tài khoản. Lượt làm bài và các phiên bản đề cũ không tự xóa. Cần theo dõi dung lượng khi dữ liệu tăng.
- **Kiểm tra thực tế** còn cần thực hiện sau khi triển khai. Thử HTTPS, đăng nhập và đăng xuất trên hai thiết bị, mở bảng quản trị bằng điện thoại, gửi tin và sao chép câu trả lời, nhập thử CSV, tải bản sao lưu và so sánh số liệu. Kết quả hiện tại chưa xác nhận tốc độ, giao diện hoặc cấu hình riêng của tài khoản PythonAnywhere.

## 5. Chạy lại kiểm thử

Chạy trong thư mục v4 đã giải nén, dùng máy thử và bản mã nguồn v3 tin cậy. Các lệnh tự tạo dữ liệu trong thư mục tạm. Không cần bản sao dữ liệu thật. Tránh dùng tài khoản đang phục vụ học sinh để chạy thử tải.

```bash
python3 -B tests/test_web.py
python3 -B tests/migration.py /duong/dan/den/ma-nguon-v3
python3 -B tests/bench.py
```

Ba lệnh bao gồm bộ kiểm thử tích hợp, nâng cấp từ v3 và phép đo WSGI. Các lần rà soát HTML, mô phỏng JavaScript và thử lệnh Bash bổ sung được thực hiện riêng khi đóng gói. Ứng dụng triển khai chỉ cần Python và SQLite.
