# PhysicStart 5.0 · Nhật ký nâng cấp từ 4.7

## Mốc 1 · Gỡ nhãn lớp và năm nút mẫu của Newton. Bổ sung bảng v5, giữ nguyên dữ liệu cũ và mở rộng xóa tài khoản

- Tệp thay đổi gồm account.py, chat.py, notebook.py, storage.py, upgrade.py.
- Đang thực hiện và còn lại — Email, hồ sơ, sổ tay, tìm kiếm, tương tác, Admin, PWA và kiểm thử.
- Giới hạn và lỗi — Chưa kiểm thử tích hợp toàn bộ. Chưa gửi Gmail thật.

## Mốc 2 · Đăng ký, liên kết và đổi email, khôi phục bằng OTP, OAuth Gmail và phiên thiết bị

- Tệp thay đổi gồm gmail_setup.py, mailer.py, recovery.py, settings_page.py, tests/test_web.py, webapp.py.
- Đang thực hiện và còn lại — Hồ sơ, trang chủ, sổ tay, tìm kiếm, Focus, tương tác, Admin, PWA và kiểm thử.
- Giới hạn và lỗi — Chưa kiểm thử tích hợp toàn bộ. Chưa gửi Gmail thật.

## Mốc 3 · Hồ sơ, mục tiêu, thống kê, hướng dẫn, giao diện, trang chủ, phiên thiết bị và xuất JSON

- Tệp thay đổi gồm account.py, drawings.py, five.css, five.js, hub.py, lessons.py, settings.js, settings_page.py, tests/test_study.py, tests/test_web.py, theory.py, webapp.py.
- Đang thực hiện và còn lại — Sổ tay, tìm kiếm, đọc, giao tiếp, Admin, PWA, kiểm thử.
- Giới hạn và lỗi — Chưa kiểm thử tích hợp toàn bộ. Chưa gửi Gmail thật.

## Mốc 4 · Sổ tay, lọc, quản lý nhóm, PDF, đánh dấu và chỉ mục tìm kiếm tách theo tài khoản

- Tệp thay đổi gồm five.css, five.js, hub.py, journal.py, lessons.py, lookup.py, workspace.js.
- Đang thực hiện và còn lại — Focus, Newton, hỗ trợ, Admin, PWA và kiểm thử.
- Giới hạn và lỗi — Chưa kiểm thử tích hợp toàn bộ. Chưa gửi Gmail thật.

## Mốc 5 · Đọc tiếp theo đoạn, Focus, Pomodoro, Newton thu nhỏ, quản lý hội thoại và đánh giá

- Tệp thay đổi gồm chat.py, drawings.py, five.css, hub.py, lessons.py, reader.py, reading.js, site.js, webapp.py.
- Đang thực hiện và còn lại — Góp ý, trợ giúp, Admin, PWA và kiểm thử.
- Giới hạn và lỗi — Chưa kiểm thử tích hợp toàn bộ. Chưa gửi Gmail thật.

## Mốc 6 · Góp ý, trợ giúp, quản trị nội dung, phiên bản, thống kê theo kỳ và giám sát email

- Tệp thay đổi gồm account.py, admin.py, dashboard.py, editions.py, five.css, five.js, hub.py, manage.py, storage.py, support.py, webapp.py, workspace.js.
- Đang thực hiện và còn lại — PWA, kiểm thử, tài liệu và phát hành.
- Giới hạn và lỗi — Chưa kiểm thử tích hợp toàn bộ. Chưa gửi Gmail thật.

## Mốc 7 · PWA, tệp đọc ngoại tuyến tách khỏi dữ liệu cá nhân, sửa liên kết sửa bài lớp 10

- Tệp thay đổi gồm app.webmanifest, bulb192.png, bulb512.png, drawings.py, editions.py, hub.py, offline.html, offline.js, offline.py, sw.js, webapp.py.
- Đang thực hiện và còn lại — Kiểm thử nâng cấp, bảo mật, giao diện, tài liệu và đóng gói.
- Giới hạn và lỗi — Chưa kiểm thử tích hợp toàn bộ. Chưa gửi Gmail thật.

## Mốc 8 · Kiểm thử chuyển dữ liệu 4.7, trình duyệt, phiên đăng nhập, chống trùng, OTP và lỗi gửi. Tinh chỉnh bản di động

- Tệp thay đổi gồm .gitignore, account.py, chat.py, five.css, five.js, hub.py, journal.py, lookup.py, offline.py, reading.js, recovery.py, settings.js, storage.py, support.py, tests/test_five.py, tests/test_web.py, tests/upgrade50.py, webapp.py.
- Đang thực hiện và còn lại — Rà soát gói cập nhật, chạy bộ kiểm thử cuối và hoàn tất tài liệu.
- Giới hạn và lỗi — Đã sửa liên kết thiếu lớp, lỗi tương thích trình duyệt và khoảng cách màn hình nhỏ. Gmail thật và thiết bị vật lý chưa xác minh.

## Mốc 9 · Chốt mã nguồn, hướng dẫn và kiểm thử phát hành. Đã áp dụng gói cập nhật lên v4.7 và so sánh từng tệp với gói đầy đủ

- Tệp thay đổi gồm README.md, five.js, hub.py, journal.py, lookup.py, storage.py, support.py.
- Đang thực hiện và còn lại — Triển khai trên tài khoản thật và cấu hình OAuth của chủ dự án khi sẵn sàng.
- Giới hạn và lỗi — 29 kiểm thử tự động đạt. Đã thử trình duyệt và ngắt máy chủ. Chưa xác minh Gmail thật, PythonAnywhere thật và cài đặt trên thiết bị vật lý.
