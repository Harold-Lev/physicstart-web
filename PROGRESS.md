# PhysicStart 6.1 · Nhật ký phát triển

Nền là bản phát hành 6.0 sạch. Mỗi mốc là bản lưu để tiếp tục phát triển. Dùng mốc cuối để thử nghiệm. Không triển khai lên máy chủ.

## 1 · Bàn 2D và mạch điện

Đã đối chiếu ZIP gốc, xác thực 100 mã, 8 biến thể và 212 lớp hoặc mặt nạ. Kiểm thử trên trình duyệt với kéo dây từ pin lí tưởng 12 V đến đèn 6 Ω cho 2 A, tháo một dây về 0 A. Bộ kiểm thử v6.0 bằng Node đạt. Đã sửa lỗi chiều cao thumbnail trên Chromium cũ. Chưa hoàn tất gắn cơ học và các phần động khác. Tiếp theo là ngàm, dây và lực.

Tệp thay đổi gồm PROGRESS.md, health.py, lab60/__init__.py, lab60/app.mjs, lab60/approved.py, lab60/art.mjs, lab60/art61/*.png, lab60/assemble.mjs, lab60/catalog.mjs, lab60/electric.mjs, lab60/files.mjs, lab60/geometry.mjs, lab60/gesture.mjs, lab60/lab.css, lab60/records.mjs, lab60/render.mjs, lab60/scene.mjs, lab60/sprites.mjs, sw.js, tests/test_lab60.py.

## 2 · Ngàm, chuyển động và tiếp xúc

Có kẹp trượt, lò xo, gắn tải, khớp, xe và ray, cảm biến theo xe, nhiệt kế, dây ôm bánh. Kiểm thử Node trên 100 bộ neo ở 0°, 90° và ba mức zoom đạt, kể cả 10 N và tháo dây. Mô hình ròng rọc vẫn lí tưởng, góc ôm là đường vẽ. Chưa kiểm tra trực quan toàn kho. Tiếp theo là các chế độ hợp nhất và rà ảnh.

Tệp thay đổi gồm lab60/app.mjs, lab60/assemble.mjs, lab60/files.mjs, lab60/geometry.mjs, lab60/gesture.mjs, lab60/light.mjs, lab60/liquid.mjs, lab60/mechanics.mjs, lab60/meters.mjs, lab60/render.mjs, lab60/sprites.mjs, tests/lab61.mjs.

## 3 · Kho 100 dụng cụ, các chế độ gộp và dữ liệu v1

Đã thử hiển thị đủ 100 hình ghép, bắt vùng chạm và mở thuộc tính ở Chromium. Đã thử giao diện sáng tối 360–1360 px. Tệp v1 với 20 mã được gộp giữ nguyên scene, start, channels, data qua IndexedDB. Đã bổ sung que đo, sửa bố trí hẹp. Cần thử lại cử chỉ, bản nâng cấp, cache và đóng gói.

Tệp thay đổi gồm lab60/app.mjs, lab60/assemble.mjs, lab60/field.mjs, lab60/files.mjs, lab60/geometry.mjs, lab60/gesture.mjs, lab60/lab.css, lab60/render.mjs, lab60/sprites.mjs, tests/lab61.mjs, tests/legacy61.physlab.

## 4 · Kiểm thử, tương thích và bộ ghép an toàn

Đã thử mạch 12 V, rút dây, đo lò xo, hai kênh dữ liệu, kéo và hủy, hai ngón mô phỏng, thu gọn kho, tải theo nhu cầu và đổi cache. Đã kiểm tra trên bản sạch ở bước đóng gói thử. Bộ ghép từ chối ghi khi thiếu xác minh hoặc mã nền lệch. Giới hạn còn lại gồm mô hình gần đúng v6.0, một số chi tiết minh họa, thiết bị thật và môi trường chạy chính thức chưa kiểm tra. Tiếp theo chỉ triển khai qua nhánh kiểm thử sau khi xem các thay đổi.

Tệp thay đổi gồm apply_lab61.py, lab60/app.mjs, lab60/sprites.mjs.
