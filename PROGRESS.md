# PhysicStart 6.2 · Nhật ký phát triển

Nền là bản phát hành 6.1 sạch. Mỗi mốc là bản lưu để tiếp tục phát triển. Dùng mốc cuối để thử nghiệm. Không triển khai lên máy chủ.

## 1 · Luồng Hooke và xuất bản

Thử trên SQLite tạm bằng hai tài khoản. Admin lưu và phát hành bản 2. Học sinh lấy 22,4525 cm với 50 g, đối chiếu 20 N/m. Đã tách nháp và bản công khai. Mốc này chỉ có Hooke.

Tệp thay đổi gồm PROGRESS.md, admin.py, hub.py, lab60/app.mjs, lab60/files.mjs, lab60/geometry.mjs, lab60/meters.mjs, lab62/__init__.py, lab62/admin.mjs, lab62/common.mjs, lab62/covers/10-01.png, lab62/guide.mjs, lab62/library.mjs, lab62/model.mjs, lab62/paint.mjs, lab62/report.mjs, lab62/rules.json, lab62/seeds.json, lab62/style.css, lessons.py, storage.py, tests/build62.mjs, webapp.py.

## 2 · 15 mẫu và ba chế độ

Dựng 15 ảnh từ cảnh thật bằng Canvas. Node đã thử 45 trường hợp, mọi giá trị điều chỉnh rời rạc và 36 seed phân rã. Trung bình 625,11 hạt sau 40 s. Ma trận giao diện đang chạy độc lập.

Tệp thay đổi gồm lab60/render.mjs, lab60/sprites.mjs, lab62/covers/10-01.png, lab62/covers/10-02.png, lab62/covers/10-03.png, lab62/covers/10-04.png, lab62/covers/10-05.png, lab62/covers/11-01.png, lab62/covers/11-02.png, lab62/covers/11-03.png, lab62/covers/11-04.png, lab62/covers/11-05.png, lab62/covers/12-01.png, lab62/covers/12-02.png, lab62/covers/12-03.png, lab62/covers/12-04.png, lab62/covers/12-05.png, lab62/guide.mjs, lab62/model.mjs, lab62/paint.mjs, lab62/seeds.json, tests/build62.mjs, tests/lab62.mjs.

## 3 · Hai lề và bộ tranh giao diện

Đã kiểm tra manifest, cấu trúc XML và tính đồng nhất hình học của 16 cặp SVG. Chạy lại 47 kiểm thử Python. Thử 45 ca trình duyệt với 15 mẫu. Điều chỉnh bố cục tùy biến trang chủ và nhãn bài trên điện thoại.

Tệp thay đổi gồm drawings.py, five.js, health.py, hub.py, lab62/__init__.py, lab62/library.mjs, lab62/manifest.json, lab62/pages.py, lab62/shell.mjs, lab62/style.css, lab62/ui62/auth-left-dark.svg, lab62/ui62/auth-left-light.svg, lab62/ui62/auth-right-dark.svg, lab62/ui62/auth-right-light.svg, lab62/ui62/margin-field-dark.svg, lab62/ui62/margin-field-light.svg, lab62/ui62/margin-motion-dark.svg, lab62/ui62/margin-motion-light.svg, lab62/ui62/margin-wave-dark.svg, lab62/ui62/margin-wave-light.svg, lab62/ui62/topic-electricity-dark.svg, lab62/ui62/topic-electricity-light.svg, lab62/ui62/topic-energy-dark.svg, lab62/ui62/topic-energy-light.svg, lab62/ui62/topic-force-dark.svg, lab62/ui62/topic-force-light.svg, lab62/ui62/topic-gas-dark.svg, lab62/ui62/topic-gas-light.svg, lab62/ui62/topic-heat-dark.svg, lab62/ui62/topic-heat-light.svg, lab62/ui62/topic-magnetism-dark.svg, lab62/ui62/topic-magnetism-light.svg, lab62/ui62/topic-momentum-dark.svg, lab62/ui62/topic-momentum-light.svg, lab62/ui62/topic-motion-dark.svg, lab62/ui62/topic-motion-light.svg, lab62/ui62/topic-nuclear-dark.svg, lab62/ui62/topic-nuclear-light.svg, lab62/ui62/topic-oscillation-dark.svg, lab62/ui62/topic-oscillation-light.svg, lab62/ui62/topic-waves-dark.svg, lab62/ui62/topic-waves-light.svg, lessons.py, offline.js, personal57.js, release62.py, support.py, sw.js, tests/import_ui62.py, tests/test_lab60.py, webapp.py.

## 4 · Tìm kiếm và Workspace

Tìm lo xo trả về Bài 33, Hooke và dụng cụ 031. Chạy 8 độ rộng ở trang chia đôi. Đã kiểm tra đổi bên và tự dừng khi ẩn ngăn. Nhãn bài không còn tràn ở 360 px.

Tệp thay đổi gồm command57.js, drawings.py, five.js, hub.py, lab60/app.mjs, lab62/guide.mjs, lab62/shell.mjs, lab62/split.mjs, lab62/style.css, lookup.py, platform57/workspace.py.

## 5 · Báo cáo thực hành và thư viện cá nhân

Báo cáo thử 76 dòng không lộ độ cứng trước đối chiếu. Thử ghi đè 7 lần, giữ tối đa 5 mốc. Phục hồi bản sao, nhân bản lúc mất mạng, đổi tài khoản thấy 0 bản của người cũ. Admin tạo mẫu số 16 từ bàn trắng, thử đủ 3 chế độ, phát hành, ẩn, khôi phục và phục hồi từ bản sao.

Tệp thay đổi gồm lab60/app.mjs, lab60/files.mjs, lab62/guide.mjs, lab62/personal.mjs, lab62/report.mjs, lab62/style.css.

## 6 · Lưu trữ tùy chọn và chia sẻ

Mặc định tắt cả hai. Thử chặn vượt hạn mức, giữ hai bản khi xung đột, thu hồi và hết hạn, ngăn tải của tài khoản khác, xóa theo chủ sở hữu. Không có tiến trình nền.

Tệp thay đổi gồm lab62/__init__.py, lab62/admin.mjs, lab62/cloud.py, lab62/online.mjs, lab62/personal.mjs, support.py, tests/test_lab62.py.

## 7 · Kiểm thử và ghép v6.1

Đã chạy 45 ca trình duyệt, 176 tổ hợp trang, kích thước và chủ đề, zoom 200%, có và thiếu tranh, mẫu 16, phân quyền, sao lưu và phục hồi. Siết kiểm tra trạng thái, giấu tốc độ khi tự đo, giữ biểu đồ lượt vừa ghi và sửa màu laser. Trình ghép kiểm tra ngữ cảnh và giữ dòng xác minh Google. Không có thẻ thật trong ZIP phát triển. Xem báo cáo đi kèm về lần ghép thử và giới hạn. Không thay chức năng Newton.

Tệp thay đổi gồm apply_lab62.py, lab60/render.mjs, lab60/sprites.mjs, lab62/__init__.py, lab62/covers/11-03.png, lab62/guide.mjs, lab62/model.mjs, lab62/personal.mjs, lab62/report.mjs, lab62/rules.json, lab62/shell.mjs, lab62/style.css, tests/build62.mjs.
