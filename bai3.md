## 1. Khái niệm phép đo: Phép đo trực tiếp và phép đo gián tiếp

Trong Vật lí học, **đo một đại lượng vật lí** là quá trình so sánh đại lượng cần tìm với một đại lượng cùng loại đã được chọn làm đơn vị chuẩn. Dựa trên cách thức thu nhận giá trị, người ta chia các phép đo thành hai loại cơ bản: **phép đo trực tiếp** và **phép đo gián tiếp**.

| **Tiêu chí** | **Phép đo trực tiếp** | **Phép đo gián tiếp** |

| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |

| **Bản chất** | Giá trị của đại lượng cần xác định được đọc thẳng trên thang chia hoặc màn hình của dụng cụ đo. | Giá trị của đại lượng cần xác định không đọc trực tiếp được mà phải tính toán thông qua một công thức liên hệ từ kết quả của các đại lượng đo trực tiếp khác. |

| **Cách thực hiện** | Sử dụng dụng cụ đo chuyên dụng áp trực tiếp vào đối tượng khảo sát. | Đo trực tiếp các đại lượng thành phần, sau đó thay vào biểu thức vật lí hoặc toán học để suy ra đại lượng cần tìm. |

| **Ví dụ điển hình** | Dùng thước đo chiều dài bàn học; dùng cân đo khối lượng vật; dùng đồng hồ bấm giây đo khoảng thời gian; dùng nhiệt kế đo nhiệt độ. | Xác định tốc độ trung bình v = s/t thông qua đo quãng đường s và thời gian t; tính khối lượng riêng ρ = m/V từ khối lượng m và thể tích V; tính diện tích hình chữ nhật S=ab từ hai cạnh đo trực tiếp. |

## 2. Bản chất và phân loại sai số trong phép đo

Trong thực tế thí nghiệm, không có phép đo nào đạt độ chính xác tuyệt đối hoàn toàn; kết quả thu được luôn có một độ lệch nhất định so với giá trị thực của đại lượng. Độ lệch đó được gọi là **sai số phép đo**. Xét theo nguồn gốc phát sinh và tính chất lặp lại, sai số gồm hai dạng chính: **sai số hệ thống** và **sai số ngẫu nhiên**.

| **Tiêu chí** | **Sai số hệ thống** | **Sai số ngẫu nhiên** |

| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |

| **Đặc điểm nhận diện** | Là sự sai lệch có tính ổn định, lặp đi lặp lại theo một quy luật tương đối cố định qua các lần đo (làm kết quả luôn thiên lệch về một phía lớn hơn hoặc nhỏ hơn giá trị thực). | Là sự sai lệch thất thường, không có nguyên nhân rõ rệt hay quy luật cố định, khiến kết quả giữa các lần đo lặp lại không hoàn toàn trùng khớp nhau. |

| **Nguyên nhân chính** | Xuất phát từ cấu tạo, đặc điểm kĩ thuật hoặc tình trạng của bản thân dụng cụ đo (ví dụ: kim cân hay kim đồng hồ không nằm đúng vạch 0 ban đầu, đầu thước bị mòn, khoảng chia vạch không đều). | Xuất phát từ giới hạn giác quan và thao tác của người thực hiện (đặt mắt đọc lệch góc, phản xạ bấm đồng hồ sớm hay muộn không đều) hoặc yếu tố nhiễu từ môi trường (gió, rung động, thay đổi nhiệt độ). |

| **Biện pháp khắc phục** | Kiểm tra và hiệu chỉnh dụng cụ về đúng điểm gốc (0) trước khi đo; lựa chọn thiết bị đo có cấp chính xác cao hơn hoặc độ chia nhỏ nhất (ĐCNN) mịn hơn. | Lặp lại phép đo nhiều lần (thường từ 3 đến 5 lần trở lên) trong cùng điều kiện thí nghiệm rồi tính **giá trị trung bình** để các sai lệch ngẫu nhiên tự triệt tiêu bớt cho nhau. |

**Lưu ý về sai số dụng cụ (ΔA_dc):** Ngay cả khi dụng cụ đã được hiệu chỉnh chuẩn xác, bản thân thang chia của dụng cụ vẫn tạo ra một giới hạn sai số hệ thống không thể triệt tiêu hoàn toàn, gọi là **sai số dụng cụ**. Trong chương trình phổ thông, giá trị ΔA_dc thường được quy ước lấy bằng **một nửa độ chia nhỏ nhất (½ ĐCNN)** đối với các dụng cụ chia vạch cơ học thông thường (như thước kẻ, bình chia độ), hoặc lấy bằng **đúng 1 ĐCNN** đối với một số thiết bị hiển thị số (như đồng hồ đo thời gian hiện số, nhiệt kế điện tử) hay tuân theo cấp chính xác do nhà sản xuất ghi trên thiết bị.

## 3. Phương pháp tính sai số của phép đo

### Sai số của phép đo trực tiếp

Giả sử tiến hành đo trực tiếp đại lượng A tổng cộng n lần, thu được các giá trị riêng lẻ là A₁, A₂, …, Aₙ. Các bước tính toán sai số lần lượt như sau:

1. **Tính giá trị trung bình (Ā):** Đây là giá trị đại diện gần với giá trị thực nhất:

= Ā = (A₁ + A₂ + … + Aₙ) / n

2. **Tính sai số tuyệt đối của từng lần đo (ΔAᵢ):** Là trị tuyệt đối hiệu số giữa giá trị trung bình và kết quả của lần đo thứ i:

= ΔAᵢ = |Ā − Aᵢ|, với i = 1, 2, …, n

3. **Tính sai số tuyệt đối trung bình (ΔĀ):** Đại diện cho mức độ sai số ngẫu nhiên của chuỗi phép đo:

= ΔĀ = (ΔA₁ + ΔA₂ + … + ΔAₙ) / n

4. **Tính sai số tuyệt đối của phép đo (ΔA):** Bằng tổng của sai số ngẫu nhiên (sai số tuyệt đối trung bình) và sai số hệ thống (sai số dụng cụ):

= ΔA = ΔĀ + ΔA_dc

5. **Tính sai số tỉ đối (sai số tương đối – δA):** Là tỉ số giữa sai số tuyệt đối và giá trị trung bình, thường biểu diễn dưới dạng phần trăm:

= δA = (ΔA / |Ā|) × 100%   (Ā ≠ 0)

*Ý nghĩa:* Sai số tỉ đối phản ánh trực tiếp **mức độ chính xác** của phép đo. Giá trị δA càng nhỏ thì phép đo càng có độ tin cậy cao.

### Sai số của phép đo gián tiếp

Khi đại lượng F được tính từ các đại lượng đo trực tiếp X, Y, …, giá trị trung bình F̄ được tính bằng cách thay các giá trị trung bình X̄, Ȳ, … vào công thức gốc. Trong phạm vi bài học, ta ước lượng sai số của F theo hai quy tắc cơ bản:

- **Quy tắc 1 – Phép cộng và phép trừ:** Sai số tuyệt đối của một tổng hay một hiệu bằng **tổng các sai số tuyệt đối** của các số hạng thành phần.

= F = X + Y hoặc F = X − Y   ⇒   ΔF = ΔX + ΔY

- **Quy tắc 2 – Phép nhân và phép chia:** Sai số tỉ đối của một tích hay một thương bằng **tổng các sai số tỉ đối** của các thừa số thành phần.

= F = X × Y hoặc F = X / Y   ⇒   δF ≈ δX + δY

= ΔF / |F̄| ≈ ΔX / |X̄| + ΔY / |Ȳ|

- **Trường hợp chứa lũy thừa, căn thức hoặc hằng số:**

- Nếu đại lượng đo có số mũ m (kể cả số mũ phân số như căn bậc hai X¹ᐟ²), với F = Xᵐ thì δF ≈ |m| × δX.

- Nếu công thức chứa các hằng số vô tỉ hay gần đúng (như π, √2...), cần chọn giá trị xấp xỉ có đủ chữ số thập phân sao cho sai số tỉ đối của hằng số đó nhỏ hơn rất nhiều (thường nhỏ hơn 1/10) so với tổng sai số tỉ đối của các đại lượng đo trực tiếp; khi đó có thể bỏ qua sai số của hằng số trong phép tính. Nếu F = kX (k là hằng số chính xác khác 0) thì ΔF = |k| × ΔX và δF = δX khi X khác 0.

- **Suy ra sai số tuyệt đối của F:** Từ sai số tỉ đối δF vừa tìm được, tính lại sai số tuyệt đối bằng công thức:

= ΔF = |F̄| × δF

*Lưu ý đổi δF từ dạng phần trăm sang số thập phân trước khi nhân.*

## 4. Quy tắc ghi kết quả đo và ví dụ minh họa

### Cấu trúc chuẩn và quy tắc làm tròn

Kết quả cuối cùng của mọi phép đo vật lí phải thể hiện đồng thời cả giá trị đại diện lẫn khoảng bất định của phép đo, được viết theo dạng chuẩn (kèm theo đơn vị):

= A = Ā ± ΔA

Khoảng giá trị ước lượng của đại lượng A trải từ Ā − ΔA đến Ā + ΔA. Để đảm bảo tính khoa học và đồng nhất, việc làm tròn số cần tuân theo **hai quy tắc**:

1. **Làm tròn sai số tuyệt đối ΔA trước:** Sai số tuyệt đối ΔA chỉ được giữ lại **1 hoặc tối đa 2 chữ số có nghĩa**. *(Trong thực hành thí nghiệm, người ta thường ưu tiên làm tròn lên ở chữ số có nghĩa cuối cùng nếu phần bỏ đi khác 0 để đảm bảo khoảng sai số không bị thu hẹp giả tạo, hoặc áp dụng quy tắc làm tròn số học tùy theo yêu cầu cụ thể của bài học).*

2. **Làm tròn giá trị trung bình Ā theo ΔA:** Chữ số cuối cùng của Ā phải dừng lại ở **đúng cùng hàng thập phân** với chữ số cuối cùng của ΔA sau khi làm tròn.

**Cách nhận diện chữ số có nghĩa (CSCN):**

- Mọi chữ số khác 0 đều là chữ số có nghĩa.

- Chữ số 0 đứng giữa hai chữ số khác 0 là chữ số có nghĩa (ví dụ: 3,05 có 3 CSCN).

- Chữ số 0 đứng ở tận cùng bên phải phần thập phân là chữ số có nghĩa (ví dụ: 2,40 có 3 CSCN).

- Các chữ số 0 đứng ở bên trái chữ số khác 0 đầu tiên **không** phải là chữ số có nghĩa (ví dụ: 0,0045 chỉ có 2 CSCN là 4 và 5).

### Ví dụ vận dụng hoàn chỉnh (đo tốc độ trung bình)

**Đề bài:** Một học sinh xác định tốc độ trung bình v = s/t của một viên bi chuyển động trên máng. Quãng đường đi được đo bằng thước cho kết quả s = (0,500 ± 0,001) m. Thời gian chuyển động đo 3 lần bằng đồng hồ hiện số (có sai số dụng cụ Δt_dc = 0,01 s) lần lượt là t₁ = 1,24 s, t₂ = 1,26 s và t₃ = 1,25 s. Hãy tính sai số và viết kết quả đo tốc độ v.

**Các bước giải chi tiết:**

1. **Xử lí phép đo trực tiếp thời gian t:**

- Giá trị trung bình: t̄ = (1,24 + 1,26 + 1,25) / 3 = 1,25 s.

- Sai số tuyệt đối từng lần đo: Δt₁ = |1,25 − 1,24| = 0,01 s, Δt₂ = |1,25 − 1,26| = 0,01 s, Δt₃ = |1,25 − 1,25| = 0,00 s.

- Sai số tuyệt đối trung bình: Δt̄ = (0,01 + 0,01 + 0,00) / 3 ≈ 0,0067 s.

- Sai số tuyệt đối của phép đo thời gian: Δt = Δt̄ + Δt_dc ≈ 0,0067 s + 0,01 s = 0,0167 s ≈ 0,02 s. Ví dụ này làm tròn đến 1 chữ số có nghĩa ở hàng phần trăm và dùng giá trị đã làm tròn ở bước sau.

= t = (1,25 ± 0,02) s

2. **Xử lí phép đo gián tiếp tốc độ trung bình v = s/t:**

- Giá trị trung bình: v̄ = s̄ / t̄ = 0,500 / 1,25 = 0,400 m/s.

- Sai số tỉ đối của các đại lượng thành phần:

= δs = (Δs / s̄) × 100% = (0,001 / 0,500) × 100% = 0,2%

= δt = (Δt / t̄) × 100% = (0,02 / 1,25) × 100% = 1,6%

- Sai số tỉ đối của tốc độ (theo quy tắc phép chia):

= δv ≈ δs + δt = 0,2% + 1,6% = 1,8%

- Sai số tuyệt đối của tốc độ:

= Δv = v̄ × δv = 0,400 × 0,018 m/s = 0,0072 m/s ≈ 0,007 m/s

*Làm tròn đến 1 chữ số có nghĩa ở hàng phần nghìn, đồng bộ với v̄ = 0,400 m/s.*

3. **Ghi kết quả đo cuối cùng:**

= v = (0,400 ± 0,007) m/s

Việc nắm chắc cách phân loại sai số, vận dụng thành thạo hai quy tắc lan truyền sai số cho phép đo gián tiếp và tuân thủ nghiêm ngặt quy ước làm tròn kết quả đo không chỉ giúp giải quyết trọn vẹn các bài tập lí thuyết Chương I, mà còn là kĩ năng nền tảng xuyên suốt mọi bài thực hành thí nghiệm của Vật lí bậc THPT.
