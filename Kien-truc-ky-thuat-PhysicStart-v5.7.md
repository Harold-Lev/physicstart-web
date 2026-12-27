# PhysicStart Web v5.7

**Sổ tay ban lập trình · Nâng cấp trực tiếp từ v5.2**

Bản phát hành giữ điểm vào WSGI, cơ sở dữ liệu theo tài khoản và các màn hình học hiện có. Phần mới tập trung ở thư mục `platform57` và các tệp trình duyệt mang hậu tố 57. Đọc `BASE52.md` để đối chiếu bản đồ trước khi chỉnh sửa, `PROGRESS.md` để xem từng mốc và báo cáo kiểm thử để xem các phép đo.

## 1. Ranh giới và luồng xử lý

Ứng dụng chạy trên Python 3.10 trở lên với SQLite. Trình duyệt làm phép tính, vẽ, đọc văn bản, quản lý tab và đợi đồng bộ. Máy chủ quyết định danh tính, quyền, phiên bản và hạn mức. Không cần Node.js khi vận hành, WebSocket hoặc tiến trình thường trú. PyJWT với phần crypto là phụ thuộc tùy chọn khi bật Google Sign-In.

~~~mermaid
flowchart TD
    B["Trang học và Cài đặt"] --> W["webapp.application"]
    D["Workspace · desk57.js"] --> B
    B --> Q["sync57.js · IndexedDB"]
    Q --> W
    W --> A["access · security · policy"]
    A --> V["API v1 · platform57.api"]
    A --> L["Trang WSGI và API cũ"]
    V --> H["hub · notebook · kit"]
    L --> H
    H --> S["storage · upgrade · schema"]
    S --> M["accounts.sqlite3"]
    S --> P["student-uid.sqlite3"]
    A -. "Tùy chọn" .-> G["google · mailer"]
~~~

| Vùng | Tệp chính | Trách nhiệm |
|---|---|---|
| Vòng đời yêu cầu | webapp.py, storage.py, access.py | Tuyến, tài nguyên được phép, phiên, CSRF, phản hồi, giao dịch và gắn đúng tệp học sinh |
| Lược đồ | upgrade.py, platform57/schema.py | Khởi tạo cũ, di trú từng bước, ghi lỗi và kiểm tra tính toàn vẹn |
| Trang và cấu hình | drawings.py, lessons.py, hub.py, settings_page.py, account.py | Khung HTML, điều hướng, tùy chọn theo người dùng, ảnh, mật khẩu, xóa và xuất dữ liệu |
| Bảo mật | platform57/security.py, platform57/google.py | Phiên, thiết bị, xác thực bổ sung, lịch sử, liên kết Google |
| Thư | mailer.py, recovery.py, gmail_setup.py | Gửi thư, ràng buộc mã OTP, khôi phục và công cụ thiết lập Gmail riêng |
| Nền tảng | platform57/api.py, platform57/policy.py | Danh sách tài nguyên, ghi theo phiên bản, chống trùng, trạng thái tính năng và hạn mức |
| Đọc, tra cứu | theory.py, texts.py, reader.py, reading.js, lookup.py, mindmap.py, glossary.py, terms.py | Hiển thị bài, vị trí đọc, mục lục, sơ đồ, thuật ngữ và tìm kiếm |
| Ghi chú | notebook.py, journal.py, workspace.js | Vùng chọn, đánh dấu, nhóm, chỉnh sửa và Sổ tay. Tệp workspace.js có từ trước Workspace nhiều tab |
| Gia sư | chat.py, newton.py, retrieval.py, knowledge.py, physics.py | Giao diện, hội thoại, truy hồi và phép tính. Giữ nguyên phần kiến thức |
| Công cụ | kit.py, kit.js, kit.css, math52.js, calc.js, graph.js, pad.js, units.js, unitdata.js, flash.js, csv52.js | Kiểm tra và lưu tài liệu, bộ phân tích, đồ thị, giấy nháp, đơn vị, ôn tập, CSV công cụ |
| Nội dung dùng chung | catalog.py, content.py, variants.py, csvbank.py, richtext.py, editions.py | Danh mục, câu hỏi, biến thể, CSV bài tập, văn bản giàu định dạng và bản biên soạn |
| Không gian học | platform57/workspace.py, desk57.js, command57.js | Khung làm việc, danh sách đích, bố cục, lệnh và trao đổi dữ liệu |
| Máy khách | site.js, five.js, settings.js, sync57.js, personal57.js, platform57.css | Khởi tạo, biểu mẫu, hàng đợi, tùy chọn, giao diện, giọng đọc và phím tắt |
| Ngoại tuyến | app.webmanifest, sw.js, offline.py, offline.js, offline.html, tools-offline.html | Tài nguyên công khai, bài tải về và công cụ độc lập |
| Quản trị | admin.py, dashboard.py, support.py, health.py, manage.py | Bảng điều khiển, hỗ trợ, số đo theo tiến trình, sao lưu, xác minh và phục hồi |

### Một lần ghi

1. `webapp.run` kiểm tra phương thức, độ dài và biểu mẫu. POST khác nguồn bị từ chối. Phiên được đối chiếu với người dùng còn hoạt động. Quyền Admin và chính sách tính năng được đánh giá ở máy chủ.
2. Các yêu cầu có thể ghi hoặc tạo tệp học sinh dùng `BEGIN IMMEDIATE` trước khi tra phiên. Việc này tránh tạo lại tệp sau khi tài khoản bị xóa đồng thời. Đây cũng là điểm gây chờ khi nhiều người truy cập.
3. `storage.accounts` mở tệp chính. `storage.attach` lấy UID từ phiên và gắn tệp riêng với tên `pupil`. Dùng rollback journal mặc định cho giao dịch qua hai tệp. Đường đọc danh sách API nhả khóa ghi trước khi đọc.
4. Kiểm tra đầu vào, quyền, phiên bản và giới hạn trước khi xác nhận. API mới lưu biên nhận cùng giao dịch với thay đổi. Lỗi nghiệp vụ trong lô có thể hoàn tác riêng từng mục. Lỗi cấu trúc hoặc lỗi SQLite có thể hủy cả yêu cầu.

## 2. Dữ liệu và phiên bản

`PHYSICSTART_DATA` trỏ ra ngoài repository, mặc định `~/physicstart-data`. Sao lưu toàn bộ tập tệp như một đơn vị. Đừng ghép thủ công tệp của hai thời điểm khác nhau.

| Cơ sở | Bảng | Nội dung và vòng đời |
|---|---|---|
| accounts.sqlite3 | users, sessions, devices, people, preferences, config, codes, limits | Tài khoản, quyền, phiên, hồ sơ, ảnh, tùy chọn, OTP và giới hạn cũ |
| main · 53 | identities | UID, mã phạm vi ngẫu nhiên, revision và stamp của hồ sơ, chính sách OTP, cảnh báo, subject Google duy nhất và email Google |
| main · 55 | trusted, presence | Bản băm mã tin cậy và hạn, nhãn phiên, lần hoạt động gần nhất cập nhật cách nhau khoảng 5 phút |
| main · 55 | events, challenge | Hoạt động bảo mật, thử thách đăng nhập, chờ gửi lại, xác nhận một lần, OIDC. Dọn sự kiện cũ khi ghi, tối đa 80 mục mỗi tài khoản trong 90 ngày gần nhất khi xem |
| student-{uid}.sqlite3 | log, margin, folders, track, toolbox | Lịch sử, ghi chú, thư mục, tiến độ và tài liệu. ID và phiên bản tài liệu được giữ qua nâng cấp |
| pupil · 53 | docs | id, body JSON, version, stamp. Khóa home, style, keys, resume và layout- theo sau bởi 24 ký tự hex. Giới hạn 44 hàng tổng cộng và 18.000 byte cho một nội dung |
| pupil · 53 | receipts | rid, bản băm yêu cầu, kết quả gọn, thời điểm. Vượt 1.500 hàng thì loại 100 hàng cũ nhất. Phạm vi chống trùng có giới hạn |
| pupil · 54 | changes | seq tự tăng, kind, ref, stamp, gone. Duy nhất theo cặp kind và ref, giữ trạng thái mới nhất kể cả dấu xóa, không phải toàn bộ lịch sử chỉnh sửa |
| Cả hai | schema_log | version, stamp, status, detail. Chỉ một hàng thành công cho mỗi mốc trong mỗi tệp. Thất bại ghi tên loại lỗi |

Tiếp tục giữ `PRAGMA user_version=4` và các mốc `release5`, `release51` của mã cũ. Sau khi khởi tạo v5.2, bảng `STEPS` định nghĩa các bước mới. **Ứng dụng 5.7, API v1, lược đồ chính 55 và lược đồ riêng 54** là bốn khái niệm độc lập. Lệnh `manage.py migrate` mở tệp hệ thống. Tệp riêng di trú khi được mở nên các bản sao có thể chứa nhiều mốc.

### Thêm một migration

1. Viết hàm có tên mới ở `platform57/schema.py`. Chọn đúng main hoặc pupil, thêm một số lớn hơn mốc cuối tương ứng vào `STEPS`. Không sửa định nghĩa một mốc đã phát hành.
2. Dùng `execute` với tham số cho giá trị, thêm cột hoặc bảng, điền dữ liệu cũ rồi tạo chỉ mục. Tránh `executescript`, `commit` hoặc I/O mạng trong hàm nâng cấp. Chọn alias rõ ràng cho bảng riêng.
3. `ensure` kiểm tra lại mốc sau khi lấy khóa, dùng savepoint, chạy quick_check trước và integrity_check sau. Khi lỗi, quay lui bước hiện tại, lưu trạng thái failed và dừng. Sau khi xử lý nguyên nhân, lần mở tiếp theo thử lại. Dữ liệu có mốc mới hơn mã sẽ bị từ chối.
4. Bổ sung kiểm thử dữ liệu cũ, chạy lặp, ngắt giữa chừng, tài khoản trống, xóa tài khoản, xuất, phục hồi, hạn mức và đồng bộ. Nếu thêm dữ liệu đăng nhập tạm, cập nhật `manage.sanitize`.

## 3. Hợp đồng API nội bộ

Đường dẫn gốc `/api/v1/`. Dùng phiên cùng nguồn. GET đọc dữ liệu, POST nhận `application/x-www-form-urlencoded` tối đa 3.600.000 byte cho API v1. Tên bảng và chủ sở hữu không do trình duyệt chỉ định. `csrf` thuộc phiên hiện hành, `scope` là mã phạm vi giúp phát hiện đổi tài khoản và `rid` gồm 24–64 ký tự hex thường, dùng lại nguyên vẹn khi gửi lại cùng thay đổi. `scope` không cấp quyền.

| Đuôi | Đọc | Ghi với op |
|---|---|---|
| profile | Tên hiển thị, lớp, tùy chọn, scope và revision | profile, goals |
| settings | Tùy chọn và phiên bản hồ sơ | reading, colors, focus, mini, theme |
| notes | Danh sách hoặc id cụ thể | free, edit, bulk, folder, save, delete, purge |
| bookmarks | Mục có nguồn và chưa bị gỡ | star, ưu tiên truyền desired bằng 0 hoặc 1 |
| folders | Danh sách thư mục | Quản lý qua notes với op=folder |
| flashcards, drawings, graphs, calculator, units | Danh mục hoặc ids phân cách bằng dấu phẩy | write với changes là chuỗi JSON chứa tài liệu đã đổi |
| workspace | items theo khóa docs | patch với id, version, base, body hoặc erase với id, version |
| analytics | Thống kê theo ngày | Đọc, tiến độ được ghi qua sync |
| storage | Dung lượng từng nhóm và hạn mức tính bằng byte | Đọc, thao tác dọn đi qua tài nguyên tương ứng |
| sync | since, limit trả items, cursor, more, scope và revision | tick hoặc batch |

GET danh sách thông thường nhận offset và limit, mặc định 30, tối đa 100, trường next cho trang tiếp. Ví dụ `GET /api/v1/sync?since=0&limit=100`. POST lô có `op=batch`, csrf và scope cấp ngoài. Giá trị `items` là chuỗi JSON của 1–20 mục. Mỗi fields chứa các giá trị chuỗi. Trình duyệt tạo rid mới cho từng thao tác. Dưới đây là cấu trúc minh họa sau khi giải mã trường items.

~~~json
[{"path":"notes","fields":{"op":"free","rid":"0123456789abcdef01234567","note":"Đọc lại phần vận tốc."}}]
~~~

Thành công trả `{"ok":true,"data":...}`. Lỗi trả `{"ok":false,"error":{"code":"conflict","message":"..."}}`. Đọc riêng từng phần tử trong `data.results` của lô, kể cả khi HTTP 200. Phần tử lỗi có ok, status và error. Dùng 400 cho đầu vào, 401 khi cần đăng nhập, 403 khi bị từ chối, 404 khi thiếu tài nguyên, 405 sai phương thức, 409 xung đột, 413 quá giới hạn, 429 quá nhiều yêu cầu, 503 tạm ngừng, 507 thiếu chỗ.

Giữ các tuyến cũ như `/api`, `/notes`, `/tools-data`, `/chat`. Chúng giữ dạng phản hồi cũ. Tài khoản, OTP, đổi mật khẩu, Google, ảnh, xuất dữ liệu và quản trị dùng các tuyến riêng. Không đưa thao tác xác thực vào hàng đợi. Khi thay đổi hợp đồng không tương thích, thêm phiên bản mới và giữ đường đọc cũ trong giai đoạn chuyển tiếp.

## 4. Đồng bộ, xung đột và ngoại tuyến

1. `sync57.js` chọn tên tài nguyên, chuyển trường biểu mẫu sang chuỗi và lọc trường bảo mật. Ghi thao tác vào kho jobs trong IndexedDB `ps-pending-57` theo scope. Không giữ mật khẩu, mã xác thực hoặc CSRF trong hàng đợi. Nếu thiếu IndexedDB, trang cảnh báo khi ngoại tuyến và không hứa hẹn lưu qua lần đóng trang.
2. Khi trực tuyến, client gom tối đa 12 mục mỗi lô, kiểm tra kích thước và gửi với CSRF mới. Mỗi lần rút hàng đợi có giới hạn. Khi lỗi kết nối, hẹn tối đa năm lần với thời gian chờ tăng gấp đôi từ 1,5 giây. Không tự lặp vô hạn khi hết phiên hoặc bị từ chối.
3. Máy chủ kiểm tra rid và nội dung. Nếu đã xử lý, trả kết quả đã ghi. Nếu dùng lại rid với dữ liệu khác, trả 409. Chỉ bỏ mục đã được xác nhận hoặc mục người dùng chủ động bỏ. Khi mất phản hồi sau khi gửi, không tạo rid khác để gửi lại cùng sửa đổi.
4. Trigger của margin, folders, track, toolbox và docs cập nhật chỉ mục changes kể cả với luồng ghi cũ. Dùng seq của SQLite thay vì đồng hồ điện thoại. Thay đổi hồ sơ có revision riêng. Đồng bộ gia tăng theo đối tượng, nên một bản vẽ đã sửa vẫn có thể cần gửi cả tài liệu.
5. Khi mở hoặc quay lại tab, có mạng hoặc bấm đồng bộ, client lấy tối đa bốn trang 100 dấu thay đổi mỗi lượt. Chỉ tăng cursor sau khi kiểm tra scope. Tab chính báo cho các vùng đang mở và gợi ý tải lại khi cần. Giao diện đang sửa không bị tải lại cưỡng bức. Không có luồng đẩy thời gian thực.
6. Hàng đợi và bản nháp được tách theo tài khoản. Khi đổi tài khoản, không nhận bản cũ vào phạm vi mới. Đăng xuất có cảnh báo nếu thay đổi chưa gửi. Dữ liệu đã được xác nhận mới có thể tiếp tục trên thiết bị khác.

| Loại | Quy tắc |
|---|---|
| Nội dung và màu ghi chú | Dùng version, baseNote, baseColor để gộp các trường độc lập. Nếu cùng sửa nội dung, xem hai bản trong Cài đặt. Bản gốc bị xóa có thể lưu lại thành ghi chú tự do |
| Thẻ, bộ thẻ, giấy nháp, đồ thị | So sánh phiên bản. Giữ cả hai bằng ID tài liệu mới khi phù hợp, ánh xạ lại ID bộ thẻ trong lô. Không trộn nét vẽ tự động |
| Bố cục | Gửi các trường đã đổi kèm bản gốc và version. Khi cùng đổi một trường, hiển thị xung đột. Bố cục có tên có thể nhân bản |
| Đánh dấu, thiết lập, tiến độ | Dùng trạng thái mong muốn, cập nhật từng trường và luật riêng của màn hình. Không có lịch sử phục hồi mọi giá trị cá nhân hóa |
| Xóa, hàng loạt, tùy chọn duy nhất | Kiểm tra bản hiện tại, giữ bản máy chủ hoặc xác nhận lại thao tác hợp lệ. Không phải mục nào cũng có ý nghĩa khi nhân đôi |

**Ranh giới lưu trữ.** `sw.js` giữ tài nguyên công khai trong `ps-shell-5.7.0` và bài đã chọn trong `ps-public-lessons`. Không cache trang tài khoản, câu trả lời API riêng, trang quản trị hay biểu mẫu OTP. Cache công khai tải trước dùng được khi mở lại mất mạng. Thao tác cá nhân sau khi mất mạng chủ yếu dựa vào trang đã xác thực và dữ liệu đã tải. Flashcard cần cho phép lưu trên thiết bị. Việc mở lại nội dung riêng có thể cần xác thực qua mạng. sessionStorage, localStorage và IndexedDB có thể bị xóa hoặc bị chặn, dữ liệu này không được mã hóa riêng. Không nên bật lưu riêng trên máy dùng chung. Giữ tab cũ cho đến khi xác nhận đã lưu và đồng bộ.

## 5. Bảo mật tài khoản và vận hành

- Phiên dùng cookie Secure, HttpOnly, SameSite=Lax. Máy chủ giữ bản băm định danh phiên, thời hạn bảy ngày. Đổi mật khẩu kết thúc các phiên. Tên thiết bị và nền tảng là mô tả gần đúng. Thu hồi phiên loại quyền truy cập máy chủ, không xóa được nội dung công khai đã tải xuống.
- OTP bổ sung mặc định tắt. Bật sau khi xác minh email. Mã đăng nhập và xác nhận hành động có mục đích riêng, ràng buộc người dùng và phiên, hết hạn sau 5 phút, dùng một lần, tối đa 5 lần thử, giới hạn gửi lại ít nhất 60 giây và có giới hạn tần suất. Xác nhận hành động cấp một lần thực hiện trong 5 phút. Tin cậy thiết bị tối đa 30 ngày có thể thu hồi.
- Khi Gmail gián đoạn, giữ phiên quản trị hợp lệ nếu còn, kiểm tra cấu hình và khôi phục dịch vụ gửi thư. Không bỏ qua kiểm tra OTP. Tài khoản đã bật OTP có thể phải chờ. Email không chống được trường hợp người khác kiểm soát hộp thư. Không có mã dự phòng.
- Giữ riêng `~/.physicstart/gmail.json` hoặc `PHYSICSTART_MAIL` và khóa otp_key hiện hành. Google Sign-In dùng tệp khác `~/.physicstart/google-web.json` hoặc `PHYSICSTART_GOOGLE` với OAuth Client Web. Không đặt hai tệp dưới thư mục mã. Chỉ yêu cầu openid, email, profile cho đăng nhập.
- POST `/auth/google` khởi tạo state, nonce và PKCE S256. Callback HTTPS của dự án là `https://physicstart.pythonanywhere.com/auth/google/callback`. Dùng PyJWT và khóa công khai JWKS kiểm tra chữ ký RS256, issuer, audience, hạn, nonce và thông tin được yêu cầu. Dùng sub làm định danh duy nhất. Không lưu access token hoặc refresh token học sinh. State sử dụng một lần. Phiên liên kết phải còn hợp lệ sau khi gọi Google.
- Email trùng không tự động nối hai tài khoản. Đăng ký mới qua Google vẫn đặt mật khẩu nội bộ để có phương thức thay thế. Với địa chỉ Google không quản lý trực tiếp, cần xác minh email bằng mã riêng trước khi dùng để khôi phục. Cấu hình đăng nhập chưa hợp lệ thì đăng nhập thường vẫn khả dụng. Xem hướng dẫn Google riêng để kiểm tra tên miền, mạng và cấu hình thật.
- HTML mặc định chặn nhúng khung. Chỉ màn hình học được cho phép dưới dạng pane mới cho phép cùng nguồn. Không mở quyền nhúng trang xác thực hoặc quản trị. Giữ chính sách CSP, kiểm tra CSRF và xử lý văn bản bằng textContent hoặc escape.
- Quy tắc chức năng tập trung tại `platform57/policy.py`. Trạng thái gồm hoạt động, bảo trì, cập nhật, chỉ Admin, tạm ẩn. Lời nhắn và thời điểm dự kiến phục vụ thông báo, không tự hẹn giờ mở lại. Công tắc cũ vẫn có hiệu lực. Chặn ngay ở tuyến và API, không chỉ ẩn nút.

### Hạn mức và theo dõi

Mặc định tổng dữ liệu được tính là 8.192 KiB mỗi tài khoản, Admin điều chỉnh được từ 256 đến 65.536 KiB. Nhóm công cụ còn có ngưỡng riêng 2.048 KiB mặc định. Tổng trên giao diện gồm ảnh, văn bản Sổ tay, thư mục, tài liệu công cụ và bố cục. Không bao gồm mọi bảng, lịch sử Newton, trang trống hay chỉ mục SQLite. Dọn bản đã xuất, kiểm tra thùng rác và bản vẽ lớn trước khi tăng hạn mức.

`PHYSICSTART_QUOTA_MB` là mốc tham chiếu nội bộ. Máy chủ kiểm tra dung lượng trống ước tính cho yêu cầu lớn. Số liệu này có thể khác hạn mức tài khoản hosting. Theo dõi cả Files, vùng tạm cho sao lưu, số lần máy chủ bận và độ trễ sau Reload. Mỗi worker tự giữ số đo sức khỏe trong bộ nhớ. Dữ liệu này đặt lại khi khởi động lại.

## 6. Mở rộng giao diện và công cụ

1. **Thêm module.** Khai báo khóa ổn định, mặc định và điều kiện phụ thuộc trong storage và policy. Kiểm tra quyền tại trang, API, tìm kiếm và điều hướng. Tạo hàm nghiệp vụ độc lập, chỉ cấp tài khoản từ phiên. Đăng ký tài nguyên tĩnh trong webapp. Xử lý trường hợp module bị tắt khi còn hàng đợi.
2. **Thêm công cụ có lưu.** Khai báo công cụ trong storage.TOOLS. Cập nhật kiểm tra kiểu, kích thước và mô hình dữ liệu trong kit.py. Đăng ký mô-đun JavaScript trong kit.js cùng các tài nguyên ngoại tuyến có thể công khai. Nối đường dẫn API trong platform57.api.TOOLS và ánh xạ phía sync57.js. Kiểm thử xuất, xóa, thay đổi giới hạn và phiên bản cũ.
3. **Đăng ký Workspace.** Dùng trang có sẵn qua `?pane=1` kết hợp các tham số trang. Kiểm tra danh sách ở platform57/workspace.py, Route57.sources, href và valid trong desk57.js. Cho phép chính xác đường dẫn, tham số và loại công cụ. Chỉ lưu tham chiếu và cấu hình trong bố cục. Khởi tạo khi cần, giữ bản nháp khi đổi vùng, giải phóng khung khi đóng. Giới hạn sáu tab, tối đa hai vùng nhìn thấy, một tab mỗi loại công cụ.
4. **Thêm lệnh.** Đăng ký khóa, nhãn tiếng Việt và hàm qua add trong command57.js. Lệnh cho nguồn hợp lệ được sinh từ sources. Kiểm tra điều kiện cho từng hành động, hỗ trợ bàn phím và nút, không đánh giá chuỗi nhập như mã. Định dạng trao đổi `{v:1,target,text,grade,lesson}`, tối đa 1.500 ký tự văn bản. Kiểm tra đích và dữ liệu, dùng cùng bộ nhận cho kéo thả và Gửi tới. Ghi chú về đồ thị dùng nội dung văn bản hoặc tham chiếu, không nhúng tệp ảnh lớn vào bố cục.
5. **Thêm giao diện.** Thêm mã ổn định vào themes trong personal57.js, xác định nền sáng hoặc tối cơ sở, thêm quy tắc theo data-skin trong platform57.css. Dùng biến màu cho nền, giấy, chữ, viền, liên kết, chọn, cảnh báo, focus và kiểm tra canvas. Thử cả khi tắt hiệu ứng, phóng chữ, chuyển tab, mở lại, xem trước rồi hủy. Không dùng giá trị tùy chọn để chèn CSS tùy ý.
6. **Phát hành.** Đổi mã phiên bản tài nguyên đồng bộ tại trang, bộ nạp công cụ, màn hình ngoại tuyến và sw.js. Tăng tên cache vỏ, không xóa bài người dùng đã tải khi chưa có phương án chuyển đổi. Mô tả thay đổi, giới hạn và thử lại với tab cũ còn mở.

## 7. Kiểm thử và khôi phục

Chạy lệnh từ thư mục gốc của bản sao phát triển trong môi trường Python riêng. Để kiểm tra chữ ký ID token bằng khóa thử, cài phụ thuộc tùy chọn. Bộ kiểm thử không cần tài khoản Google hoặc khóa thật.

~~~bash
python3 -m pip install -r requirements-google.txt
python3 -B -m unittest discover -s tests -v
python3 -B tests/upgrade57.py /duong/dan/ma-nguon-v5.2
for file in *.js tests/*.js; do node --check "$file" || exit 1; done
for file in tests/*.cjs; do node "$file" || exit 1; done
python3 -B tests/bench57.py
python3 -B tests/load57.py
PS_BENCH_ROUNDS=512 python3 -B tests/bench57.py
~~~

Hai phép đo chỉ gọi WSGI trong tiến trình với dữ liệu tạm. Khi so sánh, gọi cùng tệp đo từ thư mục gốc của từng bản. Để thử Workspace, dùng localhost HTTPS với tài khoản thử đã đăng nhập, mở `/?p=workspace&layout=sample0` và chạy `tests/workspace57.js` trong bảng điều khiển của trang cha. Thử riêng mất mạng, chuyển tài khoản, ngoại tuyến sau đóng tab và kích thước thiết bị. Workflow `.github/workflows/check.yml` chạy Python 3.10 và 3.12, Node 22, kiểm tra di trú hai lần, sao lưu và phục hồi. Workflow chỉ đọc repository và không triển khai.

**Phục hồi có kiểm soát.** Trước nâng cấp, giữ mã v5.2, cấu hình ngoài mã và bản sao dữ liệu v5.2. Dùng chức năng Sao lưu hiện có của Admin khi còn ở v5.2. Sau đây là lệnh của v5.7 với thư mục dữ liệu đã xác minh khớp WSGI. Tên đầu ra và thư mục phục hồi phải chưa tồn tại. Lệnh restore chỉ dùng khi cần thử phục hồi.

~~~bash
cd ~/physicstart-web
umask 077
python3 -B manage.py backup ~/physicstart-snapshot.zip
python3 -B manage.py verify ~/physicstart-snapshot.zip
python3 -B manage.py restore ~/physicstart-snapshot.zip ~/physicstart-restore-test
~~~

Bản sao dùng SQLite backup trong khi chặn ghi, loại phiên, thiết bị, thử thách, OTP, giới hạn tạm và secret nội bộ khỏi bản sao hệ thống. Không đụng đến khóa OTP trong cấu hình Gmail thật. Bình luận ZIP chứa mốc tạo, thống kê phiên bản và dấu kiểm SHA-256. Kiểm tra tên, kích thước, CRC khi giải nén, lược đồ, integrity_check và dấu kiểm. Dấu kiểm không xác minh ai đã tạo bản sao. Dùng nguồn tin cậy, cất kín vì còn dữ liệu cá nhân và bản băm mật khẩu. Bản sao cũ thiếu dấu kiểm được cảnh báo.

Khi quay lại, tạm dừng ghi, lưu riêng hiện trạng, phục hồi **bản trước nâng cấp** vào thư mục mới. Đối chiếu người dùng, quyền, ghi chú, thẻ và tài liệu. Chuyển về đúng commit v5.2 và đường dẫn dữ liệu tương ứng, giữ cấu hình Gmail, Reload và đăng nhập lại. Thao tác sau thời điểm sao lưu sẽ không tự nhập lại. Không chạy mã cũ để hạ lược đồ đang phục vụ.

## 8. Nhật ký thay đổi và Newton v6.0

| Mốc | Thay đổi |
|---|---|
| 5.3 | Phân hệ nền tảng, API v1, migration, trạng thái module và hạn mức |
| 5.4 | Hàng đợi theo tài khoản, con trỏ thay đổi, so sánh phiên bản và tiếp tục phiên |
| 5.5 | OTP theo mục đích, thiết bị tin cậy, hoạt động bảo mật, OIDC tùy chọn và xác minh backup |
| 5.6 | Workspace, sáu mẫu, hai vùng, tab, lệnh nhanh và trao đổi |
| 5.7 | Trang chủ, tám giao diện, đọc to, phím tắt, khả năng đọc và kiểm thử tích hợp |

Với Newton v6.0, giữ ranh giới giữa giao diện chat, truy hồi nguồn đã duyệt và phép tính. Viết bộ kiểm thử câu hỏi chuẩn trước khi thay đổi thuật toán. Kiểm tra đơn vị, số thập phân tiếng Việt, trường hợp thiếu dữ kiện và giới hạn thông tin cá nhân. Không đưa lịch sử riêng vào chỉ mục chung hoặc tự gửi tới dịch vụ ngoài. Tách thời gian xử lý khỏi khóa ghi SQLite khi tác vụ kéo dài, kiểm tra lại phiên trước khi lưu kết quả. Giữ giới hạn tần suất, xóa lịch sử, mã nguồn tham chiếu và cách mở từ Sổ tay. Đo lại trên cấu hình giới hạn trước khi tăng tải.
