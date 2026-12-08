from content import GROUPS
NOTES={title:note for _,_,title,note in GROUPS}
NOTES.update({
"Kí hiệu":"Đọc cả chữ, hình và thông số trên nhãn. Input là đầu vào, Output là đầu ra. AC chỉ dòng xoay chiều, DC chỉ dòng một chiều.",
"An toàn điện":"Kiểm tra dây, nguồn và thang đo khi chưa cấp điện. Chỉ thao tác theo hướng dẫn của giáo viên. Khi thấy hỏng, dừng và báo ngay.",
"Nhiệt và thủy tinh":"Thủy tinh nóng có thể trông giống thủy tinh nguội. Chọn đúng loại chịu nhiệt và kiểm tra nứt vỡ trước khi dùng.",
"Quang học":"Cầm kính ở vành. Quan sát trên màn hứng, không nhìn theo đường tia laser trực tiếp hoặc phản xạ.",
"Nguy cơ và biển báo":"Đọc nhãn để nhận diện nguy cơ: điện, nhiệt, cháy, ăn mòn, độc hoặc phóng xạ. Xác định lối thoát trước khi thực hành.",
"Quy tắc thao tác":"Trước buổi học, đọc hướng dẫn và dọn lối đi. Khi có bất thường, dừng thao tác và báo giáo viên. Thu gom đúng nơi quy định.",
"Cách đo":"Đo trực tiếp là đọc kết quả trên dụng cụ. Đo gián tiếp là tính từ các đại lượng đo được, chẳng hạn v = s/t.",
"Phân loại sai số":"Sai số hệ thống có quy luật, ví dụ lệch điểm không. Sai số ngẫu nhiên làm các số đo dao động. Đo lặp lại giúp đánh giá độ phân tán.",
"Sai số trực tiếp":"Tính trung bình, lấy trị tuyệt đối của độ lệch từng lần rồi lấy trung bình các độ lệch. Cộng thêm sai số dụng cụ. Sai số tỉ đối bằng 100% × ΔA / |Ā| khi Ā khác 0.",
"Sai số gián tiếp":"Với tổng hoặc hiệu, cộng sai số tuyệt đối. Với tích hoặc thương, gần đúng bằng cách cộng sai số tỉ đối. Chú ý đơn vị trước khi tính.",
"Ghi kết quả":"Viết A = (Ā ± ΔA) với cùng đơn vị và cùng hàng thập phân. Hai đầu khoảng là Ā − ΔA và Ā + ΔA."
})
