# PhysicStart Web

Website học Vật lí 10 bằng tiếng Việt. Học sinh mở đường link HTTPS, tạo tài khoản và làm bài trên trình duyệt. Máy chủ chạy Python và lưu tiến độ riêng bằng SQLite. Bản web có 3 bài, 180 câu hỏi, 60 gợi ý cho câu trả lời ngắn, tìm theo mã, sổ lỗi sai, thực hành sai số và Gia sư Newton.

## 1. Đưa mã lên GitHub bằng trình duyệt

1. Giải nén gói mã bằng **Extract All** trên Windows. Mở đến thư mục nhìn thấy trực tiếp các file `webapp.py`, `lessons.py`, `content.py`, `variants.py`, `glossary.py`, `storage.py` và `README.md`.
2. Đăng nhập [GitHub](https://github.com) và vào [New repository](https://github.com/new). Chọn chủ sở hữu là tài khoản của bạn, nhập tên **physicstart-web**, chọn **Public**, bỏ tùy chọn tạo README và bấm **Create repository**. Với cách này, mọi người có thể đọc mã nguồn và ngân hàng đáp án.
3. Trên màn hình kho trống, bấm **uploading an existing file**. Nếu kho đã có file, chọn **Add file → Upload files**. Kéo các file trong thư mục đã giải nén vào khung. Để các file Python ở cấp ngoài cùng của kho.
4. Nhập lời ghi phiên bản như `PhysicStart web đầu tiên` và chọn **Commit changes**. Kiểm tra trang chính của kho hiện ngay `webapp.py`.
5. Bấm **Code → HTTPS** và sao chép địa chỉ kết thúc bằng `.git`. Địa chỉ này dùng để máy chủ lấy mã.

## 2. Lấy mã về máy chủ miễn phí

1. Đăng ký tài khoản miễn phí tại [PythonAnywhere](https://www.pythonanywhere.com/registration/register/beginner/). Ghi lại tên tài khoản máy chủ. Đây là tài khoản của người quản trị.
2. Đăng nhập, vào **Consoles → Bash**. Chạy các lệnh bên dưới trong cửa sổ Bash trên trang PythonAnywhere. Thay `TEN_GITHUB` bằng tên chủ kho của bạn, hoặc dán URL đã sao chép.

```bash
cd ~
git clone https://github.com/TEN_GITHUB/physicstart-web.git physicstart-web
cd ~/physicstart-web
ls
python3 -c "from webapp import application; print('PhysicStart OK')"
```

Khi thấy `PhysicStart OK`, máy chủ đã đọc được mã. Bản web dùng thư viện chuẩn Python.

## 3. Tạo website và kết nối với mã Python

1. Trong PythonAnywhere, vào **Web → Add a new web app**. Chấp nhận tên miền miễn phí hiện trên màn hình, chọn **Manual configuration** và một bản **Python 3.10 trở lên**, chẳng hạn 3.12.
2. Trong trang **Web**, tìm **Code → WSGI configuration file**. Bấm vào đường dẫn của file cấu hình, chọn toàn bộ nội dung mẫu, rồi thay bằng đoạn dưới.

```python
import sys
from pathlib import Path

project = str(Path.home() / "physicstart-web")
sys.path.insert(0, project)

from webapp import application
```

3. Nhấn **Save**. Quay về **Web**, bật **Force HTTPS**, rồi nhấn **Reload**.
4. Bấm tên miền ở đầu trang **Web**. Với tài khoản ở website PythonAnywhere chính, URL thường có dạng `https://TEN_PYTHONANYWHERE.pythonanywhere.com`. Sao chép **địa chỉ thực tế** trong thanh địa chỉ để gửi cho học sinh.

## 4. Kiểm tra trước khi gửi cho lớp

1. Mở link bằng điện thoại dùng 4G/5G. Trang đầu tiên hiển thị **Đăng nhập** và **Tạo tài khoản học sinh**.
2. Tạo tài khoản thử. Vào **Tìm bài**, gõ `B03-C041`, chọn **Mở câu hỏi**, mở **Gợi ý**, nhập đáp án rồi nộp.
3. Đăng nhập cùng tài khoản trên máy tính. Trong **Lộ trình → Bài 3**, kiểm tra câu vừa làm đã có trạng thái. Mở cửa sổ riêng tư và đăng nhập bằng tài khoản khác để thử tiến độ riêng.
4. Đóng cửa sổ Bash hoặc tắt máy tính quản trị. Học sinh tiếp tục học qua đường link do dịch vụ lưu trữ cung cấp.

## 5. Cập nhật nội dung sau này

1. Sửa file trên GitHub rồi **Commit changes**. Ngân hàng câu hỏi và gợi ý nằm trong `content.py`. Giữ nguyên vị trí các câu cũ vì mã và lịch sử học dựa vào số thứ tự.
2. Trong Bash trên PythonAnywhere, chạy:

```bash
cd ~/physicstart-web
git pull --ff-only
python3 -c "from webapp import application; print('PhysicStart OK')"
```

3. Vào **Web → Reload**. Học sinh tải lại trang để xem phiên bản mới trên cùng đường link.

## Dữ liệu, chi phí và vận hành

- Mã nằm ở `~/physicstart-web`. Ứng dụng tự tạo dữ liệu riêng trong `~/physicstart-data` trên máy chủ sau khi có truy cập. File `accounts.sqlite3` lưu tài khoản và phiên đăng nhập. Mỗi học sinh có file tiến độ riêng. Thao tác cập nhật mã ở bước 5 giữ được thư mục dữ liệu này.
- Người dùng bắt đầu với tài khoản web mới. Dữ liệu học cũ trong bản Windows nằm trên máy từng người. Bản này chưa có chức năng nhập tiến độ Windows hoặc khôi phục mật khẩu qua email.
- Gia sư mặc định chọn gợi ý từ kiến thức SGK theo câu hỏi. Phần luyện tập, thí nghiệm, tra mã, chấm bài và gợi ý đều chạy trên máy chủ. Phương án miễn phí trong hướng dẫn sử dụng chế độ gợi ý này.
- Gói miễn phí hiện có một web app, một web worker, tổng dung lượng 512 MiB và thời hạn hoạt động một tháng mỗi lần gia hạn. Trước ngày hết hạn, mở **Web** và bấm **Run until 1 month from today**. Một worker xử lí lần lượt các yêu cầu, vì vậy nên thử với một nhóm nhỏ trước buổi nhiều học sinh đăng nhập đồng thời.
- Khi cần sao lưu, tải bản sao dữ liệu về nơi riêng tư. Với cơ sở dữ liệu đang được ghi, dùng chức năng backup của SQLite để tạo bản sao nhất quán. Tài khoản và tiến độ học sinh chỉ lưu trong vùng dữ liệu riêng của máy chủ.

## Nếu gặp lỗi

| Hiện tượng | Cách xử lí |
|---|---|
| Hiện trang chào mặc định của PythonAnywhere | Mở đúng **WSGI configuration file** từ tab **Web**, kiểm tra đoạn import, **Save → Reload**. |
| Báo lỗi import `webapp` | Trong Bash chạy `ls ~/physicstart-web/webapp.py`. Nếu mã nằm trong một thư mục con, chuyển file lên cấp ngoài cùng trong GitHub rồi lấy cập nhật, hoặc chỉnh đường dẫn WSGI theo thư mục thật. |
| Báo lỗi 500 hoặc 502 | Vào **Web → Log files → Error log**, xem dòng lỗi cuối sau lượt truy cập. Kiểm tra phiên bản Python, đường dẫn và quyền ghi thư mục dữ liệu. |
| Đăng nhập xong lại quay về trang đăng nhập | Mở đúng link bắt đầu bằng `https://`, bật cookie cho tên miền và kiểm tra **Force HTTPS**. |
| Web hết hạn | Đăng nhập PythonAnywhere, vào **Web**, gia hạn bằng nút **Run until…**, rồi mở lại URL. |

## Tài liệu của nhà cung cấp

- [GitHub hướng dẫn tải file lên kho](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository?platform=windows)
- [Gói miễn phí PythonAnywhere](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/)
- [Git trên PythonAnywhere](https://help.pythonanywhere.com/pages/ExternalVCS/)
- [Cấu hình web thủ công và WSGI](https://help.pythonanywhere.com/pages/Flask/)
- [Bật HTTPS](https://help.pythonanywhere.com/pages/ForcingHTTPS/)
- [Các loại cơ sở dữ liệu](https://help.pythonanywhere.com/pages/KindsOfDatabases/)
