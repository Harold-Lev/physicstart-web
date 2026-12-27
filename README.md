# PhysicStart Web v5.7

Ứng dụng WSGI thuần Python 3.10 trở lên, cơ sở dữ liệu SQLite. Đăng nhập thông thường hoạt động với thư viện chuẩn. Chỉ cần requirements-google.txt khi bật đăng nhập Google riêng hoặc muốn chạy đủ kiểm thử OIDC. Đọc tài liệu HTML đi kèm gói phát hành trước khi nâng cấp.

## Từ v5.2

1. Ghi lại commit, phiên bản Python, đường dẫn WSGI và giá trị PHYSICSTART_DATA đang dùng. Trong Quản trị → Sao lưu, tải bản sao về máy và giữ kín.
2. Giải nén gói Update vào thư mục gốc của repository, giữ nguyên các thư mục con. Đưa thay đổi lên nhánh triển khai. Không đưa bất kỳ tệp tài khoản, bản sao lưu hay OAuth nào vào Git. Không có tệp phải xóa.
3. Trong Bash, chạy lệnh dưới rồi bấm Web → Reload khi Git thành công.

~~~bash
cd ~/physicstart-web && git pull --ff-only
~~~

Bảng hệ thống nâng cấp tự động khi ứng dụng truy cập SQLite. Tệp học sinh được bổ sung cấu trúc khi truy cập lần đầu. Giữ nguyên thư mục dữ liệu bên ngoài thư mục mã nguồn. Phục hồi v5.2 cần bản sao dữ liệu trước nâng cấp cùng mã nguồn tương ứng.

## Những phần bổ sung trong v5.7

- Đọc Kien-truc-ky-thuat-PhysicStart-v5.7.md để tra cứu các API, bảng mới, phiên bản, giới hạn và cách mở rộng. BASE52.md ghi lại kiến trúc trước khi nâng cấp. PROGRESS.md chứa nhật ký theo mốc.
- platform57 tách chính sách chức năng, nâng cấp SQLite, API v1, bảo mật, Google Sign-In và Workspace. API cũ vẫn phục vụ các màn hình tương thích. Cài đặt có thêm mục bảo mật và đồng bộ.
- sync57.js lưu thao tác hợp lệ theo tài khoản, bảo vệ bản nháp và xử lý xung đột. desk57.js và command57.js mở các màn hình học hiện có trong Workspace. personal57.js và platform57.css bổ sung giao diện, trang chủ, đọc to và phím tắt.
- Tệp cấu hình đăng nhập Google nằm riêng bên ngoài mã nguồn. Tính năng này mặc định tắt. Xem Huong-dan-Google-Sign-In.html. Không chạy lại trình cấp quyền Gmail khi nâng cấp.
- Nên đồng bộ xong trên từng thiết bị trước khi chuyển phiên bản. Đóng các tab cũ sau khi lưu xong. Chỉ khôi phục dữ liệu từ bản sao đã kiểm tra vào một thư mục mới.

## Các thành phần được giữ từ v5.2

- kit.py, kit.js, kit.css quản lý năm công cụ, quyền sử dụng, bản nháp, điều hướng và đồng bộ. Mỗi tài liệu, thẻ hay bộ thẻ có phiên bản độc lập trong bảng riêng toolbox. Máy chủ kiểm tra phiên, CSRF và hạn mức trước khi ghi.
- math52.js nhận biểu thức số. calc.js và graph.js dùng chung bộ phân tích này. unitdata.js cung cấp nhóm đơn vị cho units.js. pad.js vẽ và xuất PDF. flash.js tính lịch theo UTC+7. Hai mô-đun dùng CSV chung là flash.js và graph.js. Bộ nhập bài tập vẫn độc lập.
- health.py thu số đo trên từng tiến trình. Quản trị → Tình trạng hệ thống hiển thị thống kê. Mỗi lần Reload làm mới số đo tạm. Cấu hình đặt hạn mức chung và bật từng công cụ.
- Giữ nguyên Gmail Production. Cập nhật này không cần cấp quyền lại. Để phục hồi an toàn, dùng cả bản mã và bản SQLite cùng thời điểm.
- Cập nhật số phiên bản tài nguyên ở cả kit.js, tools-offline.html và bộ nhớ đệm trong sw.js khi phát hành bản mới.


- upgrade.py quản lý thay đổi bổ sung cho dữ liệu cũ. Mốc hệ thống release5 và bảng riêng upgrade5 ngăn chạy lặp. user_version 4 tiếp tục dùng cho phần khởi tạo cũ.
- hub.py quản lý hồ sơ, tiến độ, lịch sử, cài đặt và xuất dữ liệu.
- journal.py, notebook.py và lookup.py dùng chung ghi chú theo tài khoản. Chỉ mục dùng chung chỉ chứa nội dung học đã xuất bản.
- reader.py, reading.js, chat.py, workspace.js hỗ trợ chế độ đọc, tập trung, ghi chú và Newton.
- mailer.py, recovery.py và gmail_setup.py gửi thư bằng quyền gmail.send. Tệp mặc định là ~/.physicstart/gmail.json hoặc đặt biến PHYSICSTART_MAIL trỏ đến tệp bên ngoài mã nguồn. Không có cấu hình thì đăng ký, đăng nhập và cấp mật khẩu tạm vẫn dùng được.
- dashboard.py, editions.py và support.py phục vụ báo cáo, phiên bản biên soạn, FAQ và hỗ trợ. PHYSICSTART_QUOTA_MB cho phép đặt ngưỡng tham chiếu nội bộ theo dung lượng thực tế.
- app.webmanifest, sw.js, offline.py và offline.js hỗ trợ lưu bản đọc không chứa dữ liệu tài khoản. Khi thay đổi tài nguyên giao diện, đổi số phiên bản URL trong drawings.py, offline.py, offline.html, sw.js và tên bộ nhớ giao diện trong sw.js.

## Kiểm thử riêng

~~~bash
python3 -B -m unittest discover -s tests -v
python3 -B tests/upgrade50.py /duong/dan/ma-nguon-v4.7
python3 -B tests/upgrade52.py /duong/dan/ma-nguon-v5.0
python3 -B tests/upgrade57.py /duong/dan/ma-nguon-v5.2
python3 -B tests/bench57.py
python3 -B tests/load57.py
node tests/test_map.cjs
node tests/math52.cjs
node tests/graph52.cjs
node tests/flash52.cjs
~~~

Node chỉ dùng khi kiểm thử JavaScript trên máy phát triển. Mọi bài kiểm thử tích hợp dùng thư mục tạm. Không chạy thử gửi Gmail từ mã kiểm thử. Giữ nguyên cấu hình gửi thư ngoài thư mục ứng dụng.

## Cài đặt cá nhân

- **Giao diện.** Mở Giao diện và khả năng đọc. Chọn một trong tám mẫu, xem trước và lưu. Kiểm tra mục Đồng bộ trước khi đổi thiết bị.
- **Ảnh đại diện.** Bấm Chọn ảnh, kiểm tra khung tròn rồi Lưu ảnh hoặc Hủy. Chọn JPG, PNG hoặc WebP tối đa 12 MB và 40 triệu điểm ảnh. Trình duyệt cắt giữa và thu ảnh thành PNG vuông 160 × 160 px trước khi gửi. Ứng dụng chỉ giữ ảnh hiện tại trong bảng preferences. Tính năng này cần JavaScript.
- **Đổi mật khẩu.** Nhập mật khẩu hiện tại, mật khẩu mới 10–128 ký tự và xác nhận mật khẩu mới. Dùng nút hình mắt để kiểm tra từng ô. Sau khi đổi, mọi phiên đăng nhập đều kết thúc. Nếu quản trị viên cấp mật khẩu tạm, người dùng vẫn phải đổi mật khẩu trước khi truy cập tính năng khác.
- **Xóa tài khoản.** Khi bấm Xóa tài khoản, đọc cảnh báo và kiểm tra lại tên tài khoản. Chọn Hủy để giữ nguyên. Để xóa, nhập đúng mật khẩu hiện tại rồi bấm Xóa vĩnh viễn. Quản trị viên cuối cùng đang hoạt động cần cấp quyền cho một người khác trước khi xóa tài khoản của mình.

## Phạm vi xóa và sao lưu

Yêu cầu xóa chỉ áp dụng cho tài khoản đang đăng nhập. Tài khoản, ảnh, tùy chọn, phiên đăng nhập, ghi chú, dữ liệu công cụ, lượt làm bài, lịch sử trò chuyện và hoạt động riêng sẽ bị xóa khỏi hệ thống đang chạy. Tên tài khoản trong nhật ký quản trị được ẩn. Tài liệu chung, số liệu tổng hợp không gắn danh tính và tài khoản khác được giữ lại. Đăng ký lại cùng tên sẽ tạo hồ sơ trống.

Không thể hoàn tác bằng giao diện. Các bản sao lưu đã tải xuống trước đó vẫn có thể chứa dữ liệu cũ. Bảo quản chúng riêng tư. Phục hồi một bản sao cũ có thể đưa trở lại cả tài khoản đã xóa và làm mất thay đổi sau thời điểm sao lưu. Khi cần quay lại v5.2, sao lưu hiện trạng và xem phần khôi phục trong hướng dẫn HTML.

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
4. Ghi chú lưu theo tài khoản, lớp và số bài. Trong trang đã mở, trình duyệt hỗ trợ IndexedDB có thể giữ tạm thao tác khi mất mạng. Cần mạng và phiên đúng tài khoản để lưu lên máy chủ. Mỗi bài có tối đa 150 đánh dấu cho mỗi tài khoản. Mỗi vùng chọn tối đa 1.200 ký tự và mỗi ghi chú tối đa 1.500 ký tự. Khi văn bản thay đổi, hệ thống tìm lại đoạn trích. Nếu không thể xác định duy nhất, nội dung ghi chú vẫn còn trong danh sách.
5. Người khác không thấy các ghi chú này trên trang học. Bản sao lưu hệ thống chứa cả dữ liệu cá nhân, nên Admin cần giữ bản sao ở nơi riêng tư.

## Khôi phục vào thư mục mới

Dùng thư mục đích chưa tồn tại. Sau khi kiểm tra bản sao, đổi PHYSICSTART_DATA trong cấu hình WSGI nếu cần rồi Reload.

```bash
python3 -B manage.py verify /duong/dan/backup.zip
python3 -B manage.py restore /duong/dan/backup.zip /duong/dan/thu-muc-khoi-phuc-moi
```

Phông notation.woff là một tập con của DejaVu Sans cho ký hiệu khoa học. Thông báo bản quyền và giấy phép được giữ trong bảng tên của phông.
