## Phân loại phép đo
- *Phép đo trực tiếp:* Xác định giá trị đại lượng ngay trên dụng cụ đo (ví dụ: dùng thước đo chiều dài, dùng cân đo khối lượng).
- *Phép đo gián tiếp:* Tính toán giá trị đại lượng cần tìm thông qua một công thức liên hệ từ các đại lượng đo trực tiếp (ví dụ: đo quãng đường và thời gian rồi tính tốc độ).

## Phân loại sai số
- *Sai số hệ thống:* Có tính quy luật ổn định, làm kết quả luôn lệch về một phía so với giá trị thực. Nguyên nhân thường do cấu tạo dụng cụ (**sai số dụng cụ ΔA_dc**, thường lấy bằng nửa độ chia nhỏ nhất hoặc một độ chia nhỏ nhất của dụng cụ tùy quy ước) hoặc do chưa hiệu chỉnh điểm 0.
- *Sai số ngẫu nhiên:* Xuất hiện không theo quy luật do tác động bất ngờ từ môi trường, hạn chế giác quan hoặc thao tác người đo. Cách khắc phục hiệu quả là lặp lại phép đo nhiều lần (n lần) rồi lấy trung bình cộng.

## Hệ thống công thức xử lí sai số phép đo trực tiếp
- Giá trị trung bình: **A_tb = (A₁ + A₂ + ... + Aₙ) / n**
- Sai số tuyệt đối ứng với từng lần đo: **ΔAᵢ = |A_tb − Aᵢ|**
- Sai số ngẫu nhiên trung bình: **ΔA_tb = (ΔA₁ + ΔA₂ + ... + ΔAₙ) / n**
- Sai số tuyệt đối của phép đo: **ΔA = ΔA_tb + ΔA_dc**
- Sai số tỉ đối (cho biết mức độ chính xác của phép đo, càng nhỏ càng chính xác): **δA = (ΔA / A_tb) × 100%**

## Quy tắc xác định sai số của phép đo gián tiếp
- Với tổng hoặc hiệu (F = X ± Y): Sai số tuyệt đối bằng tổng các sai số tuyệt đối của từng số hạng: **ΔF = ΔX + ΔY**.
- Với tích hoặc thương (F = X·Y hoặc F = X / Y): Sai số tỉ đối bằng tổng các sai số tỉ đối của các thừa số: **δF = δX + δY**.
- Với lũy thừa (F = Xⁿ): **δF = n · δX** (và nếu nhân hằng số k: **Δ(k·X) = |k| · ΔX**).

## Quy tắc ghi kết quả đo
- Dạng chuẩn: **A = A_tb ± ΔA** (kèm đơn vị).
- Sai số tuyệt đối ΔA thường được làm tròn đến tối đa 2 chữ số có nghĩa (hoặc 1 chữ số có nghĩa tùy mức độ yêu cầu).
- Giá trị trung bình A_tb phải được làm tròn đến cùng hàng thập phân với chữ số có nghĩa cuối cùng của ΔA.
