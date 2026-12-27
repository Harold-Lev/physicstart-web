# Bản đồ trước khi sửa · 123 tệp v5.2

- webapp.application → run (216 dòng) phân phối WSGI, xác thực, form, quản trị. Rủi ro chung ở cách đóng transaction, CSRF và header cache. Tách phần mới theo chức năng và dùng chung nơi cấp phiên.
- storage.accounts → upgrade.system, performance, richtext. storage.attach → upgrade.pupil, private_index, tools. Bảo toàn user_version=4 cho v4, thêm sổ phiên bản độc lập sau v5.2, theo dõi thay đổi cả đường ghi cũ. SELECT count(*) FROM users lặp 9 lần kể cả tests, sessions 4. Dùng truy vấn gộp cho dung lượng, phân trang và index phiên bản.
- lessons → hub → journal, notebook, kit. Tái sử dụng panel, header, document, biểu mẫu, toolbar và công cụ qua trang con. admin.handle (75 dòng) → dashboard, editions, support, manage. settings_page.view (68) đã có giao diện minh họa, avatar, ba ô mật khẩu, xác nhận mất dữ liệu hai bước.
- chat.view → newton.turn (150) → physics.read_problem (119). Bản 5.2 đã bỏ badge và hàng gợi ý. Giữ API hội thoại. Giữ dữ liệu bài, CSV, các module chuyên môn và scope Gmail.
- Mã JS dùng chung qua PS và kit. Tách lệnh, bố cục, tuỳ chọn và hàng đợi. Giữ trang ngoại tuyến công khai tách khỏi nội dung theo phiên.
- So sánh thân hàm Python theo AST thấy trùng tearDownClass và identity trong kiểm thử độc lập. Logic trùng ở nhiều nơi gồm kiểm tra công cụ, giới hạn, fetch, ràng buộc phiên. Tập trung chính sách mới và tái sử dụng các trình kiểm tra cũ.
