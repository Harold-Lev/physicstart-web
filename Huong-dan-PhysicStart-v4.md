# PhysicStart Web v4 · Cập nhật từ v3

Hướng dẫn dành cho website [physicstart.pythonanywhere.com](https://physicstart.pythonanywhere.com/). Sau khi nâng cấp, học sinh dùng đường dẫn và tài khoản cũ. Chỉ người quản trị cần tải bộ mã nguồn.

**Thứ tự an toàn** là đặt mã v4 ở thư mục riêng, tạm ngừng ghi vào v3, sao lưu, chạy nâng cấp rồi đổi cấu hình WSGI. Giữ cả mã v3 và bản sao dữ liệu v3 để quay lại nếu cần. Không đưa SQLite hay ZIP sao lưu lên GitHub. Mở từng bước theo thứ tự. Gặp lỗi thì dừng trước khi thực hiện lệnh tiếp theo.

## 1. Chuẩn bị

1. Đăng nhập website v3 bằng tài khoản của chính bạn. Ghi lại tên đăng nhập và tiến độ một bài để đối chiếu. Nếu cần, đăng ký một tài khoản riêng cho người quản trị. Chỉ cấp quyền cho tài khoản mà bạn đã xác nhận thuộc về mình.
2. Vào PythonAnywhere → **Web** → chọn website → **Code** → mở **WSGI configuration file**. Sao chép toàn bộ nội dung cũ vào nơi riêng tư. Ghi lại phiên bản Python và đường dẫn dự án. Ví dụ của v3 thường là `~/physicstart-web`.
3. Kiểm tra thư mục dữ liệu. Mặc định là `~/physicstart-data`. Nếu WSGI có đặt `PHYSICSTART_DATA`, dùng đúng đường dẫn đó trong cả Bash và WSGI. **Bash không tự nhận biến được khai báo trong tệp WSGI.**
4. Vào **Files** trên PythonAnywhere, mở thư mục chính của tài khoản, tải lên `PhysicStart-Web-v4.zip`. Giữ nguyên tên. Không tải bản sao dữ liệu vào thư mục mã.
5. Vào **Consoles → Bash**. Các lệnh dùng `python3` từ 3.10 trở lên. Nếu trang Web dùng một bản khác, thay `python3` nhất quán bằng lệnh tương ứng, chẳng hạn `python3.12`.

```bash
cd ~
python3 --version
export PHYSICSTART_DATA="$HOME/physicstart-data"
ls -lh "$PHYSICSTART_DATA/accounts.sqlite3"
du -sh "$PHYSICSTART_DATA"
python3 -m zipfile -t PhysicStart-Web-v4.zip
```

Nếu không tìm thấy `accounts.sqlite3`, kiểm tra đường dẫn v3 và dừng ở đây. Không tạo đại một thư mục rỗng vì web sẽ trông như mất tài khoản. Kiểm tra dung lượng trống ở trang Files. Cần chỗ cho tệp ZIP, mã mới, phần dữ liệu bổ sung và bản sao. Khi sao lưu, còn cần chỗ tạm cho cơ sở dữ liệu lớn nhất.

## 2. Giải nén bên cạnh v3

Dùng thư mục mới. Nếu `mkdir` báo đã tồn tại, kiểm tra nội dung rồi chọn một tên trống khác và dùng tên đó cho các bước sau.

```bash
cd ~
mkdir physicstart-web-v4 && python3 -m zipfile -e PhysicStart-Web-v4.zip physicstart-web-v4
cd ~/physicstart-web-v4
ls webapp.py manage.py samples/*.csv
python3 -B -c "from webapp import application; print('Import OK')"
```

Lệnh import chỉ kiểm tra nạp mã. Chưa trỏ website vào v4. Cách này không cần thay đổi GitHub để chạy thử trên máy chủ.

### Tệp phải cập nhật nếu dùng kho GitHub hiện tại

| Nhóm | Tệp |
|---|---|
| Thay mã v3 cùng tên | `webapp.py`, `storage.py`, `lessons.py`, `variants.py`, `drawings.py`, `theme.css` |
| Thêm mới bên cạnh webapp.py | `access.py`, `admin.py`, `catalog.py`, `chat.py`, `csvbank.py`, `knowledge.py`, `manage.py`, `newton.py`, `physics.py`, `retrieval.py`, `site.js` |
| Giữ nguyên từ v3 | `content.py`, `glossary.py`, `ink.woff` |
| Giữ đúng đường dẫn | `samples/mc.csv`, `samples/tf.csv`, `samples/short.csv` |
| Nên lưu cùng dự án | `.gitignore`, `README.md`, hai tệp hướng dẫn và báo cáo, thư mục `tests/` |

Trên GitHub dùng **Add file → Upload files**. Đưa các tệp và thư mục con đã giải nén vào cùng cấp với webapp.py, rồi chọn **Commit changes**. Không xóa tệp cũ trước. Không tải duy nhất ZIP vào kho. Nếu sửa v3 riêng sau khi nhận gói gốc, hãy đối chiếu các sửa đổi trước khi thay chúng.

Nếu muốn tiếp tục dùng Git thay cho bước giải nén, có thể tạo thư mục v4 bằng `git clone` từ kho đã cập nhật, sau đó làm tiếp bước 3. Nếu đã triển khai bằng ZIP, thư mục đó không tự liên kết GitHub. Chạy `git pull` trong thư mục v3 không cập nhật thư mục v4.

## 3. Tạm ngừng ghi và sao lưu v3

Chọn lúc ít học sinh truy cập. Sau khi đã sao chép tệp WSGI cũ, tạm thay **toàn bộ** WSGI bằng đoạn ngắn sau. Bấm **Save**, sau đó **Web → Reload**. Kiểm tra đường dẫn web hiển thị thông báo. Kết thúc các phiên Bash khác đang ghi dữ liệu.

```python
def application(environ, start_response):
    text = "PhysicStart đang nâng cấp. Em quay lại sau ít phút nhé.".encode("utf-8")
    start_response("503 Service Unavailable", [
        ("Content-Type", "text/plain; charset=utf-8"),
        ("Retry-After", "300"),
        ("Content-Length", str(len(text))),
    ])
    return [text]
```

Quay lại Bash. Tên tệp sao lưu phải chưa tồn tại. Lệnh này dùng cơ chế backup của SQLite, không chạy migration. Nếu bạn dùng đường dẫn dữ liệu tùy chỉnh, thay dòng export trong mọi khối lệnh.

```bash
cd ~/physicstart-web-v4
export PHYSICSTART_DATA="$HOME/physicstart-data"
python3 manage.py backup "$HOME/physicstart-v3-before.zip"
python3 -m zipfile -t "$HOME/physicstart-v3-before.zip"
python3 -m zipfile -l "$HOME/physicstart-v3-before.zip"
```

Kiểm tra có `accounts.sqlite3` và các tệp học sinh đã tồn tại. Vào **Files**, tải ZIP sao lưu xuống nơi riêng tư. Gói này có dữ liệu cá nhân, mật khẩu đã băm và phiên đăng nhập. Bảo vệ như một tệp mật. Nếu chưa sao lưu được thì dùng lại WSGI v3 và xử lý lỗi trước.

## 4. Nâng cấp và cấp quyền Admin đầu tiên

```bash
cd ~/physicstart-web-v4
export PHYSICSTART_DATA="$HOME/physicstart-data"
python3 manage.py migrate
```

Đối chiếu số tài khoản, câu hỏi và lượt làm. Với gói v3 chuẩn, số câu ban đầu là 180. Nếu số tài khoản bỗng bằng 0 hoặc dữ liệu không đúng, **chưa mở web cho lớp**. Xem bước 9. Có thể chạy lại lệnh migrate trên cùng dữ liệu vì hệ thống đánh dấu phiên bản và giữ nguyên các mã đã tạo.

Thay `ten_cua_ban` bằng **tên đăng nhập của chính bạn trên PhysicStart**, không phải tên tài khoản PythonAnywhere. Dùng Bash quản trị riêng tư.

```bash
python3 manage.py grant ten_cua_ban
```

Tài khoản vừa được cấp quyền sẽ phải đăng nhập lại. Không có mật khẩu Admin mặc định. Lệnh không tạo tài khoản mới. Nếu chưa có tài khoản nào, có thể mở v4 theo bước 5, đăng ký, quay lại Bash rồi cấp quyền. Khi mở một Console mới, nhớ chạy lại `cd` và `export` trước lệnh quản trị.

Để chuyển quyền sau này, cấp Admin cho người mới, xác nhận người đó vào được trang quản trị rồi mới chạy `python3 manage.py demote ten_cu`. Hệ thống chặn việc hạ quyền, khóa hoặc xóa quản trị viên hoạt động cuối cùng. Việc cấp và hạ quyền chỉ thực hiện từ Bash.

## 5. Mở v4 tại đường dẫn cũ

Thay đoạn bảo trì tạm ở bước 3 trong tệp WSGI bằng đoạn dưới. Nếu v3 đã có cấu hình riêng cần thiết khác, giữ các dòng đó và đường dẫn dữ liệu cũ. V4 không gọi Ollama hoặc bất kỳ máy chủ AI nào.

```python
import os
import sys
from pathlib import Path

home = Path.home()
os.environ["PHYSICSTART_DATA"] = str(home / "physicstart-data")
sys.path.insert(0, str(home / "physicstart-web-v4"))
from webapp import application
```

Bấm **Save → Web → Reload**, bật **Force HTTPS**. Không ánh xạ thư mục dữ liệu vào **Static files**. Mã Python tự phục vụ ba tài nguyên `/theme.css`, `/site.js`, `/ink.woff`. Nếu đã ánh xạ những đường dẫn này đến bản cũ, cập nhật hoặc bỏ ánh xạ cũ.

1. Đăng nhập tại [trang chính](https://physicstart.pythonanywhere.com/). Chọn **Quản trị** hoặc mở [trang Admin](https://physicstart.pythonanywhere.com/admin).
2. Kiểm tra học sinh cũ còn đúng tiến độ. Thử bằng một cửa sổ riêng tư với tài khoản học sinh. Truy cập trực tiếp /admin phải bị từ chối.
3. Vào **Tìm bài**, gõ `B03-C041`. Ghi lại quãng đường trong đề rồi bấm **Hỏi Newton**. Một thẻ mới mở để giữ nguyên đề chưa nộp. Bấm **Xem lời giải đầy đủ** để đối chiếu.
4. Thử làm bài, đăng xuất rồi đăng nhập từ điện thoại. Kiểm tra tiến độ và lịch sử. Nếu báo lỗi 500, xem **Web → Error log**. Đừng gửi công khai nội dung nhật ký chứa dữ liệu riêng tư.

## 6. Sử dụng trang quản trị

- **Tổng quan** hiển thị dữ liệu thật. Một tài khoản hoạt động là tài khoản đã đăng nhập hoặc có hoạt động trên web trong ngày theo giờ Việt Nam. Các khoảng 7 và 30 ngày bao gồm hôm nay. Tỉ lệ đúng tính trên lượt nộp, bao gồm làm lại. V3 không lưu ngày làm nên lượt cũ chỉ vào tổng. Xếp hạng giữ các lượt lịch sử dù sau đó đề bị ẩn.
- **Bài học** cho phép đặt thứ tự, thêm lý thuyết, công thức, trọng tâm và ví dụ. Số thứ tự hiển thị không đổi số bài trong mã câu. Nhấn **Lưu nháp** để sửa tiếp hoặc **Xem trước** để xem trước khi lưu. Chỉ **Xuất bản** mới đưa nội dung ra trang học. Bản nháp của bài đang mở không thay đổi bản mà học sinh nhìn thấy.
- **Câu hỏi** hỗ trợ tìm mã, lọc, phân trang, sửa và xuất CSV. Mỗi bài có bộ đếm riêng. Sau B03-C060 là B03-C061, kể cả khi một số câu cũ đã bị xóa mềm. Không chuyển một câu đã cấp mã sang bài khác. Nếu cần, tạo câu mới trong bài đích rồi ẩn câu cũ.
- **Ẩn** giữ dữ liệu. **Xóa mềm** chuyển vào thùng rác. Chọn bộ lọc **Thùng rác → Khôi phục**, kiểm tra và xuất bản lại. Ẩn một bài cũng ngăn truy cập các câu và kiến thức gắn riêng với bài đó. Tiến độ lưu lại và sẽ hiện lại khi mở bài.
- **Tài khoản** cho phép tìm tên, bấm tên để xem tiến độ, khóa, mở khóa và đặt mật khẩu tạm cho học sinh. Gửi mật khẩu tạm cho đúng học sinh qua kênh riêng. Mọi phiên cũ bị thu hồi và học sinh phải tự đổi ở lần đăng nhập sau. Chọn tên tài khoản trên thanh đầu để tự đổi mật khẩu. Không thể xem mật khẩu hiện tại.
- **Bảng tin** hỗ trợ thông báo và lịch sử cập nhật. **Cấu hình** quản lý các tính năng, bảo trì, cảnh báo và giới hạn. Sau khi bật bảo trì nội bộ v4, Admin vẫn đăng nhập và vào /admin được. Khi cần quay về v3 hoặc sao chép ngoài ứng dụng, dùng chế độ tạm dừng ghi ở bước 3.
- **Nhật ký** lưu người thực hiện, giờ, thao tác và đối tượng. Mặc định giữ 500 dòng. **Sao lưu** yêu cầu nhập lại mật khẩu Admin rồi trả ZIP riêng tư. Cơ sở dữ liệu lớn có thể vượt thời gian phục vụ một request. Khi đó hãy sao lưu bằng Bash vào lúc ít người dùng.

## 7. Biên soạn câu hỏi và nhập CSV

Tải mẫu tại **Nhập và xuất CSV** hoặc dùng ba tệp trong thư mục `samples`. Lưu UTF-8, dùng dấu phẩy phân cột, giữ nguyên hàng tiêu đề. Khi nội dung có dấu phẩy, bao bằng dấu nháy kép. Các tệp mẫu đã có sẵn một câu hợp lệ. Nếu dùng Excel, chọn định dạng **CSV UTF-8** rồi kiểm tra dấu phân cột.

| Cột | Cách dùng |
|---|---|
| ma | Để trống khi nhập mới. Khi xuất, cột này chứa mã đã cấp. |
| bai | Số bài đã tạo, ví dụ 3. |
| dang | mc cho trắc nghiệm, tf cho đúng sai, short cho trả lời ngắn. |
| chu_de, de_bai | Chủ đề để nhận diện lỗi lặp lại và nội dung đề. |
| dap_an | Trắc nghiệm có một đáp án đúng. Đúng sai dùng Đúng hoặc Sai. Trả lời ngắn có thể dùng ~ để ngăn các cách viết tương đương. |
| phuong_an_sai | Chỉ trắc nghiệm, từ 1 đến 5 phương án, cách nhau bằng ~. |
| loi_giai, goi_y, chu_thich | Lời giải bắt buộc. Nên nhập gợi ý cho câu ngắn và chú thích cho từng chủ đề. |
| phan_hoi | Phản hồi sai riêng theo thứ tự các phương án sai, cách nhau bằng ~. |
| huong_dan | Dòng đầu là công thức, các dòng sau hướng dẫn thay số cho Newton. Có thể để trống. |

Dùng các biến hiện trong mục **Biến ngẫu nhiên cho phép**. Ví dụ `{a}` nhận giá trị nguyên từ 8 đến 26, `{gap}` từ 1 đến 5, `{hi}` bằng tổng hai biến, `{double}` gấp đôi a. Mọi vị trí trong cùng đề dùng chung một bộ số liệu. Không viết biểu thức Python, phép gọi hàm hay truy cập thuộc tính. Khi nhập đáp án số nên ghi đơn vị trong đề, ví dụ “bao nhiêu cm?”. Không đưa đơn vị vào đáp án nếu câu yêu cầu một số trần.

Chọn CSV hoặc dán văn bản, nhấn **Kiểm tra và xem trước**, đọc các dòng rồi mới bấm **Nhập và xuất bản**. Tối đa 250 câu và 600 KB mỗi lần. Một dòng sai sẽ chặn cả lô. Mã cũ, đề trùng trong cùng bài, biến lạ và phương án trùng bị chặn. Dữ liệu xuất phục vụ đối chiếu và lưu riêng. Việc nhập chỉ tạo mới để tránh sửa nhầm câu đã có. Khi cần sửa câu cũ, tìm theo mã trên trang Câu hỏi. CSV chứa đáp án nên không chia sẻ cho học sinh khi muốn giữ kín lời giải.

## 8. Quản lý Newton

1. Chọn **Gia sư Newton → Thêm mới**. Chọn bài hoặc mục dùng chung, điền tên khái niệm và định nghĩa. Thêm các cách học sinh hay gọi, cách nhau bằng `|`. Ví dụ `sai số tương đối|sai số tỉ đối|ss tuong doi`.
2. Điền bản dễ hiểu, bản chi tiết, lỗi hay gặp, đơn vị và ví dụ. Mỗi mẫu trả lời bổ sung nằm trên một dòng. Nếu muốn dùng nút tạo bài tương tự, điền một mã câu đang mở. Kiểm tra nội dung rồi xuất bản. Hỏi lại trong cuộc trò chuyện mới để thử từ khóa có dấu và không dấu.
3. Vào **Công thức** để xem và sửa lời giải thích của công thức. Vào **Cấu hình** để bật hoặc tắt từng nhóm tính toán. Một công thức viết bằng văn bản không tự trở thành chương trình tính. Muốn hỗ trợ phép tính mới, bổ sung hàm có kiểm tra dữ kiện trong `physics.py` và thêm kiểm thử trước khi dùng.
4. Trong **Câu cần bổ sung**, hệ thống chỉ thống kê cụm từ học tập được phép giữ. Tên tài khoản, số điện thoại, thư điện tử và nguyên văn tin nhắn không được đưa vào danh sách này. Một số câu sẽ gộp thành “Nội dung khác”. Chọn **Soạn câu trả lời**, biên soạn và tự kiểm chứng. Newton không tự xuất bản nội dung.
5. Mặc định mỗi tài khoản gửi tối đa 10 lượt trong 60 giây, mỗi lượt tối đa 600 ký tự. Giữ 100 tin gần nhất, tương ứng 50 cặp hỏi đáp, tính cả các cuộc trò chuyện trước. **Trò chuyện mới** bắt đầu ngữ cảnh trống. **Xóa lịch sử** xóa trao đổi của tài khoản đang đăng nhập và không xóa kết quả học. Nếu hạ giới hạn, dữ liệu dư được dọn theo đợt khi phát sinh hoạt động.
6. Thử lần lượt “Sai số tuyệt đối là gì?”, “Cho ví dụ”, “Giải thích dễ hiểu hơn”, “0,1 cm đúng không?”. Hoặc nhập “10,1; 10,2; 10,3 cm. Sai số dụng cụ 0,05 cm”. Tách các lần đo bằng dấu chấm phẩy, dùng cùng đơn vị. Khi chỉ biết mã câu, chọn lượt làm trong danh sách gần đây hoặc tạo ví dụ mới. Để giữ đúng thứ tự phương án, dùng **Hỏi Newton** ở đề hoặc kết quả.

Sau khi nâng cấp, các thay đổi nội dung được lưu trong SQLite. Việc sửa tệp nội dung ban đầu rồi Reload không thay đổi nội dung đang xuất bản. Dùng Admin để cập nhật nội dung. Khi cần thay đổi thuật toán, tính năng hoặc bảo mật, vẫn phải cập nhật mã nguồn và Reload.

## 9. Khôi phục khi có lỗi

Nếu chưa chạy migration và chưa khởi động v4, chỉ cần phục hồi tệp WSGI cũ và Reload. Nếu đã chạy v4, **không chạy mã v3 trực tiếp trên dữ liệu đã nâng cấp**.

1. Tạm dừng ghi như bước 3. Nếu đã có học sinh dùng v4, lưu thêm một bản sao v4 trước khi chuyển thư mục. Khôi phục mốc v3 sẽ không có những lượt học phát sinh sau thời điểm tạo bản sao đó.
2. Trong Bash, khôi phục bản sao đáng tin cậy vào một đường dẫn **chưa tồn tại**. Lệnh không ghi đè thư mục hiện có.

```bash
cd ~/physicstart-web-v4
python3 manage.py restore "$HOME/physicstart-v3-before.zip" "$HOME/physicstart-restore-v3"
```

3. Phục hồi nội dung WSGI v3 đã sao chép, gồm đường dẫn mã nguồn v3. Đặt dòng dưới trước `from webapp import application`, sau mọi dòng cũ từng đặt biến dữ liệu. Kiểm tra tài khoản và tiến độ sau khi Reload.

```python
import os
from pathlib import Path
os.environ["PHYSICSTART_DATA"] = str(Path.home() / "physicstart-restore-v3")
```

Bản sao v4 cũng khôi phục theo cách tương tự vào thư mục mới, nhưng phải dùng mã v4. Giữ thư mục dữ liệu cũ đến khi đối chiếu xong. Không trộn tệp học sinh giữa các bản sao vì ID tài khoản có thể khác.

## 10. Vận hành trong gói miễn phí

Không có dịch vụ trả phí bổ sung. Mã không mở kết nối mạng ra ngoài và không dùng tiến trình chạy nền. Máy cá nhân có thể tắt. Với gói Free, kiểm tra hạn trang web và gia hạn trên tab Web theo ngày hiển thị. Dung lượng của Admin chỉ đo các tệp SQLite trong thư mục dữ liệu. Mã, các ZIP, tệp tạm, nhật ký máy chủ và tệp khác vẫn chiếm hạn mức tài khoản. Cảnh báo mặc định ở 80% của 512 MiB, có thể hạ ngưỡng. Không có cơ chế tự xóa tài khoản hoặc lịch sử làm bài.

Tham khảo [giới hạn PythonAnywhere Free](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/) và [hỗ trợ SQLite](https://help.pythonanywhere.com/pages/KindsOfDatabases/). Với một web worker, hãy thử trước với một nhóm nhỏ, nhất là khi cả lớp đăng nhập cùng lúc.
