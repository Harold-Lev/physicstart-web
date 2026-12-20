"""Seed only. Published records in SQLite are the runtime source of truth."""
from content import BANK,question_code
from glossary import NOTES

# Topic, aliases, simple explanation, example, typical misconception.
CORE=[
('Đối tượng và mục tiêu','vat li la gi|vat ly la gi|doi tuong nghien cuu|muc tieu cua vat li|vat chat|nang luong','Vật lí tìm quy luật để giải thích và dự đoán hiện tượng.','Một viên bi rơi và ánh sáng qua kính đều là đối tượng nghiên cứu.','Vật lí còn nghiên cứu nhiệt, điện và ánh sáng.'),
('Sự phát triển của Vật lí','lich su vat li|galilei|einstein|van vat hap dan|vat li co dien|thuyet tuong doi','Quan sát, thí nghiệm và lí thuyết giúp sửa những dự đoán chưa đúng.','Newton xây dựng định luật vạn vật hấp dẫn. Einstein phát triển thuyết tương đối.','Uy tín của người đưa ra giả thuyết không thay thế kiểm chứng.'),
('Vật lí và công nghệ','cong nghe|pin quang dien|cach mang cong nghiep|may hoi nuoc|cam bien','Kiến thức vật lí giúp chế tạo thiết bị. Thiết bị mới lại giúp ta quan sát tốt hơn.','Pin quang điện biến đổi năng lượng ánh sáng thành điện năng.','Khi đánh giá một ứng dụng, nhớ xét cả tác động môi trường.'),
('Phương pháp thực nghiệm','thuc nghiem|gia thuyet|kiem chung|bien doc lap|bien phu thuoc|pp thuc nghiem','Đưa ra dự đoán rồi làm thí nghiệm để kiểm tra.','So sánh hai cốc nước giống nhau ở hai nhiệt độ để xem tốc độ bay hơi thay đổi ra sao.','Nếu đổi nhiều yếu tố cùng lúc, ta khó tìm được nguyên nhân.'),
('Phương pháp mô hình','mo hinh|chat diem|mo hinh toan hoc|mo hinh vat chat|pp mo hinh','Mô hình giữ lại những đặc điểm quan trọng cho câu hỏi đang xét.','Có thể coi ô tô đi giữa hai thành phố là chất điểm nếu chỉ quan tâm vị trí.','Xem lại giả thiết khi dự đoán lệch nhiều so với thực tế.'),
('Kí hiệu','ky hieu|nhan thiet bi|input|output','AC là dòng xoay chiều, DC là dòng một chiều. Input là đầu vào, Output là đầu ra.','Nhãn Output 6 V DC cho biết điện áp đầu ra một chiều 6 V.','Không chỉ nhìn số vôn. Cần kiểm tra loại dòng và hướng dẫn sử dụng.'),
('An toàn điện','an toan dien|dien giat|thang do|mach dien|day dien','Ngừng thao tác khi có bất thường, giữ khoảng cách và báo giáo viên.','Thang 0,6 A không đo được dòng dự kiến 1,2 A. Hãy hỏi giáo viên về thang phù hợp.','Không chạm vào người còn tiếp xúc với nguồn điện.'),
('Nhiệt và thủy tinh','thuy tinh|coc nong|nhiet ke|binh nut|chiu nhiet','Cốc nóng có thể trông giống cốc nguội. Hãy hỏi người phụ trách trước khi cầm.','Thấy cốc nứt thì báo giáo viên và đổi dụng cụ.','Không dùng tay thử nhiệt độ của vật vừa đun.'),
('Quang học','laser|laze|thau kinh|tia sang|man hung','Quan sát vệt sáng trên màn hứng theo hướng dẫn.','Gương có thể đổi hướng chùm tia laser.','Không nhìn trực tiếp vào chùm tia hoặc tia phản xạ.'),
('Nguy cơ và biển báo','bien bao|canh bao|an mon|phong xa|de chay|doc hai|tia set','Nhận dạng biểu tượng trước khi thao tác.','Tam giác vàng có tia sét cảnh báo nguy hiểm về điện.','Không suy đoán độ an toàn chỉ từ màu sắc chai lọ.'),
('Quy tắc thao tác','an toan phong thi nghiem|phong thuc hanh|su co|mui khet|quy tac an toan|noi quy','Đọc hướng dẫn, dọn lối đi và hỏi giáo viên khi chưa rõ.','Thấy khói bất thường thì dừng thao tác, cảnh báo và báo giáo viên.','Không tự ý thử cách lắp mới.'),
('Cách đo','do truc tiep|do gian tiep|phep do|dung cu do','Đọc độ dài trên thước là đo trực tiếp. Tính tốc độ từ độ dài và thời gian là đo gián tiếp.','Đo được 20 m trong 4 s thì tốc độ trung bình là 5 m/s.','Khi đo chiều dài, lấy số chỉ cuối trừ số chỉ đầu.'),
('Phân loại sai số','sai so he thong|sai so ngau nhien|lech diem khong|phan loai sai so','Sai số hệ thống làm kết quả lệch theo quy luật. Sai số ngẫu nhiên làm các lần đo dao động.','Cân trống luôn chỉ 2 g là dấu hiệu có độ lệch điểm không.','Đo lặp lại không tự sửa được độ lệch cố định.'),
('Sai số trực tiếp','sai so truc tiep|sai so phep do truc tiep','Lấy trung bình các độ lệch tuyệt đối rồi cộng sai số dụng cụ theo quy ước của bài.','Độ lệch trung bình 0,05 cm và sai số dụng cụ 0,05 cm cho sai số 0,10 cm.','Không cộng các độ lệch có dấu rồi mới lấy trị tuyệt đối.'),
('Sai số gián tiếp','sai so gian tiep|sai so cua tong|sai so cua tich|sai so cua hieu|sai so cua thuong','Tổng và hiệu dùng sai số tuyệt đối. Tích và thương dùng gần đúng tổng sai số tỉ đối.','Hai cạnh có sai số 1% và 2% thì sai số tỉ đối diện tích xấp xỉ 3%.','Phép trừ hai độ dài vẫn cộng hai sai số tuyệt đối theo quy tắc giới hạn.'),
('Ghi kết quả','viet ket qua|ghi ket qua do|lam tron|can tren|can duoi|khoang ket qua','Ghi số đo ở giữa, sau dấu ± là sai số tuyệt đối.','(8,38 ± 0,02) cm tương ứng khoảng 8,36 đến 8,40 cm.','Không ghi giá trị trung bình đến nhiều hàng thập phân hơn sai số.'),
]
EXTRA=[
('Sai số','sai so|sai so phep do|sai so la gi','Sai số đo là độ chênh giữa giá trị đo và giá trị đúng hoặc giá trị tham chiếu. Khi chưa biết giá trị đúng, ta thường ước lượng sai số.','Khi đo cùng một vật, các lần đọc có thể khác nhau một chút.','Thước chỉ 10,1 cm, độ dài chuẩn 10,0 cm. Độ chênh là 0,1 cm.','Sai số không nhất thiết là do làm sai thao tác.','|A đo − A chuẩn| khi biết giá trị chuẩn','Cùng đơn vị với đại lượng đo',26),
('Sai số tuyệt đối','sai so tuyet doi|ss tuyet doi|sai so td|do lech tuyet doi|delta a','Độ lệch tuyệt đối của lần đo thứ i là khoảng cách từ số đo Aᵢ đến trung bình Ā. Phân biệt nó với sai số tuyệt đối của cả phép đo.','Lấy số lớn trừ số nhỏ để biết chúng cách nhau bao nhiêu.','Trung bình 10,0 cm, một lần đo 10,1 cm. Hãy tìm độ lệch tuyệt đối của lần đó.','Độ lệch tuyệt đối không âm. Sai số của cả phép đo còn xét sai số dụng cụ.','ΔAᵢ = |Aᵢ − Ā|. Với cả phép đo, ΔA = ΔA trung bình + ΔA dụng cụ.','Cùng đơn vị với A, ví dụ cm',46),
('Sai số tỉ đối','sai so tuong doi|sai so ty doi|sai so ti doi|ss tuong doi|sai so phan tram|ti le sai so','Sai số tỉ đối (còn gọi là sai số tương đối) so sánh sai số tuyệt đối ΔA với độ lớn của giá trị đo Ā khác 0.','Đổi phần sai lệch thành phần trăm của số đo.','Đo được 50 s với sai số tuyệt đối 1 s. Tính sai số tỉ đối.','Khi tính theo phần trăm, đừng quên nhân 100. Không chia cho 0.','δA = ΔA / |Ā| × 100%','% (tỉ số không thứ nguyên)',50),
('Giá trị trung bình','trung binh cong|so do trung binh|trung binh|gia tri tb','Lấy tổng các số đo cùng đại lượng, cùng đơn vị chia cho số lần đo n.','Chia đều tổng số đo cho tất cả các lần đo.','Ba lần đo 9,9 cm, 10,0 cm và 10,1 cm. Tìm giá trị trung bình.','Chia cho số lần đo, kể cả khi hai lần trùng nhau.','Ā = (A₁ + … + Aₙ) / n','Cùng đơn vị với số đo',45),
('Sai số tuyệt đối trung bình','do lech tuyet doi trung binh|sai so trung binh|sai so ngau nhien trung binh','Là trung bình cộng các độ lệch tuyệt đối so với giá trị trung bình.','Tính từng khoảng cách tới trung bình rồi chia tổng cho số lần đo.','Ba độ lệch tuyệt đối là 1 mm, 0 mm và 1 mm. Tính trung bình các độ lệch.','Vẫn tính lần có độ lệch bằng 0.','ΔĀ = (|A₁ − Ā| + … + |Aₙ − Ā|) / n','Cùng đơn vị với A',47),
('Sai số dụng cụ','sai so dung cu|ssdc|sai so cua thuoc','Sai số dụng cụ được xác định theo chỉ dẫn của thiết bị hoặc quy ước cụ thể trong đề bài.','Độ chia nhỏ nhất là khoảng giá trị giữa hai vạch liên tiếp.','Nếu đề quy ước lấy nửa độ chia nhỏ nhất và thước chia 1 mm thì sai số dụng cụ là 0,5 mm.','Không mặc định mọi dụng cụ đều lấy nửa độ chia nhỏ nhất.','ΔA dụng cụ = ĐCNN / 2 chỉ khi đề quy ước như vậy','Cùng đơn vị với thang đo',49),
('Tốc độ trung bình','toc do|toc do trung binh|quang duong|van toc trung binh','Tốc độ trung bình là tổng quãng đường s chia cho tổng thời gian t dương. Vận tốc trung bình dùng độ dịch chuyển và có hướng.','Xem trung bình mỗi giây đi được bao nhiêu mét.','Xe đi 20 m trong 4 s. Tính tốc độ trung bình.','Không lấy trung bình cộng các tốc độ nếu thời gian từng chặng khác nhau.','v = s / t, s = v × t, t = s / v khi v > 0','m/s hoặc km/h',41),
]
# More precise entries take precedence over a broad topic that mentions the same word.
SPECIAL=[
(1,54,'Chất điểm','mo hinh chat diem','Một vật có thể coi là chất điểm khi kích thước của nó không đáng kể so với khoảng cách đang xét.','Ta thu cả vật thành một điểm để theo dõi vị trí.','Có thể coi xe là một điểm trên bản đồ liên tỉnh, nhưng khi đỗ xe phải xét kích thước.','Không phải vật nhỏ nào cũng luôn là chất điểm.',''),
(1,44,'Thuyết tương đối','einstein|anh xtanh','Thuyết tương đối gắn với Albert Einstein, mô tả mối liên hệ giữa không gian, thời gian và chuyển động.','Ở tốc độ rất lớn, những dự đoán quen thuộc của cơ học cổ điển có thể không còn chính xác.','Cần xét hiệu ứng tương đối tính khi đồng bộ đồng hồ vệ tinh định vị.','Không hiểu “tương đối” là mọi dự đoán đều đúng.',''),
(1,43,'Định luật vạn vật hấp dẫn','van vat hap dan|hap dan|luc hap dan','Newton mô tả lực hút giữa các vật có khối lượng.','Hai vật có khối lượng hút nhau.','Trái Đất hút quả táo và quả táo cũng hút Trái Đất.','Hai lực này tác dụng lên hai vật khác nhau.','N (niutơn)'),
(1,51,'Giả thuyết','du doan khoa hoc','Giả thuyết là cách giải thích hoặc dự đoán tạm thời có thể kiểm chứng.','Nêu một ý tưởng rồi nghĩ cách thử xem nó có đúng không.','Dự đoán rằng nước ấm bay hơi nhanh hơn rồi làm thí nghiệm đối chiếu.','Chưa kiểm chứng thì chưa thể xem là kết luận.',''),
(1,46,'Pin quang điện','pin mat troi','Pin quang điện chuyển năng lượng ánh sáng thành điện năng.','Ánh sáng chiếu vào pin giúp tạo ra dòng điện trong mạch kín phù hợp.','Máy tính bỏ túi có thể chạy bằng pin quang điện.','Phân biệt với thiết bị dùng ánh sáng để đun nóng nước.',''),
(2,44,'Điện áp','hieu dien the|don vi v|von ke','Điện áp hay hiệu điện thế giữa hai điểm được đo bằng vôn kế.','Đọc số vôn giữa hai đầu thiết bị.','Nhãn 6 V cho biết mức điện áp ghi trên thiết bị.','V là kí hiệu đơn vị, không phải kí hiệu ampe.','Vôn (V)'),
(2,46,'Cường độ dòng điện','ampe ke|ampe|thang do dong dien','Cường độ dòng điện cho biết lượng điện tích đi qua một tiết diện dây trong một đơn vị thời gian.','Đại lượng này được đo bằng ampe kế.','Dòng dự kiến 1,2 A vượt giới hạn thang 0,6 A.','Không chọn thang có giới hạn nhỏ hơn giá trị dự kiến.','Ampe (A)'),
(2,41,'Dòng điện xoay chiều','ac|dien xoay chieu','Dòng điện xoay chiều có chiều thay đổi tuần hoàn, kí hiệu AC.','Dòng điện đổi chiều luân phiên.','Trên bộ nguồn, cổng AC chỉ loại dòng xoay chiều.','Không suy luận loại dòng chỉ từ trị số điện áp.','Cường độ dòng điện đo bằng ampe (A).'),
(2,1,'Dòng điện một chiều','dc|dien mot chieu','Dòng điện một chiều có chiều không đổi, kí hiệu DC.','Dòng điện đi theo một chiều xác định.','Pin thông thường cấp dòng điện một chiều cho mạch phù hợp.','Chú ý cực dương và cực âm trên nguồn.','Cường độ dòng điện đo bằng ampe (A).'),
(2,13,'Nhiệt kế','nhiet ke thuy tinh|dung cu do nhiet do','Nhiệt kế là dụng cụ đo nhiệt độ.','Đọc nhiệt độ trên thang chia hoặc màn hình.','Nhiệt kế chỉ 25 °C. Nếu nhiệt kế vỡ, tránh xa và báo giáo viên.','Không tự thu gom chất lỏng lạ khi nhiệt kế vỡ.','Độ Celsius (°C) hoặc kelvin (K) tùy thang đo.'),
(3,1,'Phép đo trực tiếp','do truc tiep','Lấy số đo bằng cách so sánh trực tiếp với đơn vị qua dụng cụ đo.','Đọc số chỉ của dụng cụ đo đại lượng đang cần tìm.','Đọc chiều dài một chiếc bút bằng thước.','Việc phải lấy trung bình nhiều lần đọc không tự biến phép đo thành gián tiếp.','Cùng đơn vị với đại lượng đo.'),
(3,41,'Phép đo gián tiếp','do gian tiep','Xác định một đại lượng từ các đại lượng đã đo và hệ thức liên hệ chúng.','Ta tính kết quả từ những đại lượng đã biết.','Tính tốc độ trung bình từ quãng đường và thời gian.','Cần đổi đơn vị nhất quán trước khi tính.','Phụ thuộc đại lượng cần tìm.'),
(3,44,'Sai số hệ thống','lech diem khong','Sai số hệ thống có quy luật, thường do dụng cụ, phương pháp hoặc điều kiện đo.','Cân có thể luôn báo dư cùng một lượng.','Nếu cân trống chỉ 2 g và độ lệch giữ nguyên thì trừ 2 g khỏi số đọc.','Lấy trung bình không tự loại bỏ độ lệch cố định.','Cùng đơn vị với số đo.'),
(3,45,'Sai số ngẫu nhiên','sai so ngau nhien la gi','Sai số ngẫu nhiên thay đổi khó dự đoán giữa các lần đo.','Các lần đo có thể chênh nhau dù ta cố làm giống nhau.','Bấm giờ bằng tay có thể sớm hoặc muộn một chút mỗi lần.','Không loại bỏ số liệu chỉ vì nó khác dự đoán.','Cùng đơn vị với số đo.'),
(3,43,'Độ chia nhỏ nhất','dcnn|do chia nho nhat cua thuoc','Độ chia nhỏ nhất là hiệu giá trị giữa hai vạch chia liên tiếp trên thang đều.','Tìm hai vạch gần nhau nhất và xem chúng cách nhau bao nhiêu.','Giữa 0 và 1 cm có 10 khoảng đều thì mỗi khoảng dài 1 mm.','Đếm số khoảng, không đếm số vạch.','Cùng đơn vị với thang đo.'),
]

def articles():
    for tag,aliases,simple,example,mistake in CORE:
        b,i=next((b,i) for b,qs in BANK.items() for i,q in enumerate(qs) if q['tag']==tag)
        extra={'Sai số gián tiếp':('Δ(A ± B) = ΔA + ΔB. Với tích hoặc thương, δ ≈ δA + δB.','Cùng đơn vị với kết quả khi tính Δ, % khi tính δ'),
               'Sai số trực tiếp':('ΔA = ΔĀ + ΔA dụng cụ','Cùng đơn vị với A'),
               'Ghi kết quả':('A = (Ā ± ΔA) đơn vị','Theo đại lượng đang đo'),
               'Cách đo':('v = s / t cho tốc độ trung bình','m/s nếu s tính bằng m, t tính bằng s'),
               'Kí hiệu':('','Điện áp đo bằng vôn (V), cường độ dòng điện bằng ampe (A).')}
        formula,unit=extra.get(tag,('',''))
        yield b,dict(title=tag,aliases=aliases,definition=NOTES[tag],simple=simple,
            detail=NOTES[tag]+' '+example,formula=formula,unit=unit,example=example,mistake=mistake,
            related=question_code(b,i),patterns='')
    for tag,aliases,definition,simple,example,mistake,formula,unit,num in EXTRA:
        yield 3,dict(title=tag,aliases=aliases,definition=definition,simple=simple,
            detail=definition+' '+formula+' '+mistake,formula=formula,unit=unit,example=example,
            mistake=mistake,related=question_code(3,num-1),patterns='')

    for b,n,title,aliases,definition,simple,example,mistake,unit in SPECIAL:
        yield b,dict(title=title,aliases=aliases,definition=definition,simple=simple,
            detail=definition+' '+example+' '+mistake,formula='',unit=unit,example=example,
            mistake=mistake,related=question_code(b,n-1),patterns='')

# Published as editable text with each original numeric question. First line gives
# the relation; the following line substitutes the numbers for this specific turn.
WORKINGS={
 (1,58):'s = v × t, trong đó v là tốc độ, t là thời gian.\ns = {a} × 3 = {triple} m.',
 (1,59):'Độ chênh = |vị trí dự đoán − vị trí đo|.\n|{pred} − {a}| = {gap} m.',
 (1,60):'Độ tăng quãng đường = tốc độ × thời gian.\n{a} × 2 = {double} m.',
 (2,45):'Mức vượt = điện áp nguồn − mức tối đa cho phép.\n{hi} − {a} = {gap} V.',
 (2,46):'So sánh giá trị dự kiến với giới hạn từng thang.\n0,6 A < 1,2 A < 3 A. Chỉ thang 3 A bao phủ giá trị cần đo.',
 (3,41):'v = s / t. Quãng đường s tính bằng m, thời gian t tính bằng s.\nv = {double} / 2 = {a} m/s.',
 (3,42):'Chiều dài = số chỉ cuối − số chỉ đầu.\n{hi} − {a} = {gap} cm.',
 (3,43):'Độ chia nhỏ nhất = khoảng giá trị / số khoảng chia đều.\n1 cm = 10 mm. Lấy 10 / 10 = 1 mm.',
 (3,44):'Khối lượng đã hiệu chỉnh = số chỉ − độ lệch điểm không.\nCân đang báo dư {a} g nên trừ {a} g.',
 (3,45):'Ā = (A₁ + A₂ + A₃) / 3.\n({lo} + {a} + {hi}) / 3 = {a} cm.',
 (3,46):'ΔAᵢ = |Aᵢ − Ā|, với Aᵢ là số đo của lần đang xét.\n|{lo} − {a}| = {gap} s.',
 (3,47):'ΔĀ = (ΔA₁ + ΔA₂ + ΔA₃) / 3.\n({gap} + 0 + {gap}) / 3 ≈ {mad} mm.',
 (3,48):'ΔA = độ lệch trung bình + sai số dụng cụ.\n{gap} + 1 = {plus} mm.',
 (3,49):'Theo quy ước của đề, Δ dụng cụ = ĐCNN / 2.\n{g2} / 2 = {gap} mm.',
 (3,50):'δt = Δt / |t| × 100%. Δt là sai số tuyệt đối của thời gian t.\n{gap} / 50 × 100% = {g2}%.',
 (3,51):'Với L = a + b, ta ước lượng ΔL = Δa + Δb.\n{gap} + 2 = {plus2} mm.',
 (3,52):'Với L = a − b, vẫn cộng sai số tuyệt đối.\n0,3 + 0,2 = 0,5 mm.',
 (3,53):'Diện tích S = a × b nên δS ≈ δa + δb.\n{gap}% + 2% = {plus2}%.',
 (3,54):'Tốc độ v = s / t nên δv ≈ δs + δt.\n1% + {gap}% = {plus}%.',
 (3,55):'Δv = |v| × δv, với δv đổi từ phần trăm thành số thập phân.\n10 × {gap} / 100 = {tenth} m/s.',
 (3,56):'Cận dưới = giá trị trung tâm − sai số tuyệt đối.\n{a} − {gap} = {lo} cm.',
 (3,57):'Cận trên = giá trị trung tâm + sai số tuyệt đối.\n{a} + {gap} = {hi} s.',
 (3,58):'ΔA = (cận trên − cận dưới) / 2.\n({hi} − {lo}) / 2 = {gap} mm.',
 (3,59):'Làm tròn giá trị trung bình tới cùng hàng thập phân với sai số.\nVì chữ số hàng phần nghìn là 6, ta tăng hàng phần trăm từ 7 lên 8.',
 (3,60):'1 m = 100 cm.\n0,0{gap} × 100 = {gap} cm.'
}
