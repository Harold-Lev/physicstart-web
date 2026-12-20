GROUPS = [
    (0, 3, "Đối tượng và mục tiêu", "Vật lí tìm quy luật về vận động của vật chất và năng lượng. Vận động ở đây bao gồm cả những biến đổi như nóng lên. Học Vật lí còn giúp em dùng bằng chứng để giải quyết vấn đề."),
    (3, 6, "Sự phát triển của Vật lí", "Từ quan sát và suy luận, các nhà khoa học ngày càng chú trọng thực nghiệm. Galilei kiểm tra dự đoán bằng thí nghiệm. Newton xây dựng cơ học cổ điển. Thuyết tương đối và thuyết lượng tử mở ra Vật lí hiện đại."),
    (6, 10, "Vật lí và công nghệ", "Khi tìm nguyên lí của một thiết bị, hãy theo dõi năng lượng đi vào, biến đổi và đi ra. Khi đánh giá công nghệ, xét cả lợi ích và tác động tới môi trường."),
    (10, 15, "Phương pháp thực nghiệm", "Từ câu hỏi và quan sát, đưa ra dự đoán có thể kiểm tra. Thay đổi một yếu tố, giữ các yếu tố khác tương đương, đo và đối chiếu với dự đoán trước khi kết luận."),
    (15, 20, "Phương pháp mô hình", "Mô hình giữ lại đặc điểm cần thiết để trả lời một câu hỏi. Có thể dùng vật mẫu, ý tưởng lí tưởng hóa hoặc biểu thức toán học. Cần đối chiếu dự đoán với thực tế để biết khi nào mô hình dùng được."),
]

TITLES = ['Làm quen với Vật lí', 'Các quy tắc an toàn trong phòng thực hành Vật lí', 'Thực hành tính sai số trong phép đo. Ghi kết quả đo']
PAGES = ['7–11', '12–16', '17–19']
BANK = {b: [] for b in range(1,len(TITLES)+1)}
HINTS = {}

def question_code(b,i):
    return f"B{b:02d}-C{i+1:03d}"
