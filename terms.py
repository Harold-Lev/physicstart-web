"""Definitions for the supplied 34 lessons, inserted once per term on the first suitable line."""
import re
from html import escape

WORDS = {
    'thực nghiệm':'Dùng quan sát hoặc phép đo trong điều kiện xác định để kiểm tra một dự đoán.',
    'mô hình':'Cách biểu diễn đơn giản một vật hay hiện tượng, chỉ giữ những đặc điểm cần nghiên cứu.',
    'giả thuyết':'Một cách giải thích tạm thời có thể kiểm tra bằng quan sát hoặc thí nghiệm.',
    'điện áp định mức':'Điện áp mà nhà sản xuất quy định để thiết bị hoạt động bình thường.',
    'cách nhiệt':'Làm giảm sự truyền nhiệt giữa các vật hay giữa vật và môi trường.',
    'phép đo gián tiếp':'Tìm một đại lượng qua công thức liên hệ với những đại lượng đã đo trực tiếp.',
    'sai số hệ thống':'Độ lệch lặp lại theo một quy luật, chẳng hạn do cân chưa được chỉnh về 0.',
    'sai số ngẫu nhiên':'Phần sai số thay đổi khó đoán giữa những lần đo trong cùng điều kiện.',
    'sai số tỉ đối':'Tỉ số giữa sai số tuyệt đối và độ lớn giá trị đo, thường ghi theo phần trăm.',
    'hệ quy chiếu':'Vật mốc, hệ tọa độ gắn với mốc và cách đo thời gian để mô tả chuyển động.',
    'chất điểm':'Vật có kích thước nhỏ đến mức có thể bỏ qua trong bài toán đang xét.',
    'quỹ đạo':'Đường mà vật vạch ra khi chuyển động trong một hệ quy chiếu.',
    'độ dịch chuyển':'Vectơ từ vị trí đầu đến vị trí cuối. Nếu quay lại đúng chỗ cũ thì độ dịch chuyển bằng 0.',
    'vô hướng':'Chỉ cần giá trị và đơn vị để mô tả, không có hướng trong không gian.',
    'vectơ':'Đại lượng có độ lớn và hướng, thường được biểu diễn bằng một mũi tên.',
    'vận tốc tức thời':'Vận tốc của vật ở một thời điểm xác định.',
    'cổng quang điện':'Cảm biến phát hiện lúc vật chắn hoặc thôi chắn tia sáng để đo thời gian.',
    'độ dốc':'Độ thay đổi theo trục đứng chia cho độ thay đổi tương ứng theo trục ngang.',
    'tiếp tuyến':'Đường thẳng biểu diễn hướng của đường cong ngay tại điểm đang xét.',
    'gia tốc':'Mức thay đổi của vectơ vận tốc theo thời gian. Đổi hướng cũng làm xuất hiện gia tốc.',
    'độ biến thiên':'Giá trị cuối trừ giá trị đầu. Kết quả có thể âm, dương hoặc bằng 0.',
    'rơi tự do':'Chuyển động rơi khi chỉ có trọng lực tác dụng lên vật.',
    'chân không':'Môi trường gần như không có vật chất, nên lực cản của không khí có thể bỏ qua.',
    'nam châm điện':'Nam châm tạo ra từ trường nhờ dòng điện chạy qua cuộn dây.',
    'parabol':'Đường cong có dạng chữ U hoặc chữ U úp ngược, như quỹ đạo ném xiên khi bỏ qua lực cản gần mặt đất.',
    'tầm ném xa':'Khoảng cách theo phương ngang từ điểm ném đến điểm rơi.',
    'hợp lực':'Một lực duy nhất có tác dụng tương đương với các lực đang xét cùng tác dụng lên chất điểm.',
    'đồng quy':'Các đường thẳng chứa các lực cùng đi qua một điểm.',
    'quán tính':'Xu hướng giữ nguyên vận tốc của vật. Khối lượng càng lớn thì càng khó thay đổi vận tốc.',
    'phản lực':'Lực do vật thứ hai tác dụng trở lại vật thứ nhất trong một tương tác. Với vật đặt trên bàn, mặt bàn đỡ vật bằng một lực hướng lên.',
    'trọng lực':'Lực hút của Trái Đất tác dụng lên vật, hướng thẳng đứng xuống dưới ở gần mặt đất.',
    'lực căng':'Lực kéo do dây đang căng tác dụng lên vật, có phương dọc theo dây.',
    'ma sát nghỉ':'Lực ma sát ngăn hai bề mặt bắt đầu trượt tương đối với nhau.',
    'hệ số ma sát trượt':'Tỉ số giữa độ lớn lực ma sát trượt và phản lực pháp tuyến trong mô hình ma sát trượt.',
    'pháp tuyến':'Đường vuông góc với bề mặt tại điểm đang xét.',
    'chất lưu':'Chất có thể chảy và thay đổi hình dạng theo vật chứa, gồm chất lỏng và chất khí.',
    'lực cản':'Lực của môi trường chống lại chuyển động tương đối của vật trong môi trường đó.',
    'máy gia tốc hạt':'Thiết bị dùng điện trường để làm tăng năng lượng chuyển động của các hạt mang điện.',
    'độ dịch chuyển góc':'Góc quét của bán kính nối tâm với vật, có dấu phụ thuộc chiều quay đã chọn.',
    'phản lực pháp tuyến':'Thành phần lực của mặt tiếp xúc tác dụng lên vật theo phương vuông góc với mặt tiếp xúc.',
    'áp lực':'Lực ép có phương vuông góc với bề mặt bị ép.',
    'lực hướng tâm':'Hợp lực gây ra gia tốc hướng vào tâm trong chuyển động tròn đều, ví dụ lực căng dây khi quay một vật trên mặt bàn nhẵn.',
    'gia tốc hướng tâm':'Gia tốc hướng vào tâm quỹ đạo và làm thay đổi hướng của vận tốc trong chuyển động tròn đều.',
    'mốc thế năng':'Vị trí được chọn để thế năng bằng 0. Thay mốc không làm thay đổi hiệu thế năng giữa hai vị trí.',
    'cánh tay đòn':'Khoảng cách vuông góc từ trục quay đến đường thẳng chứa lực.',
    'moment lực':'Đại lượng đặc trưng cho tác dụng làm quay của lực quanh một trục, tính bằng lực nhân cánh tay đòn.',
    'ngẫu lực':'Hai lực song song, ngược chiều, cùng độ lớn, khác giá và cùng tác dụng lên một vật.',
    'lực kế':'Dụng cụ đo độ lớn của lực, thường có thang chia theo niutơn (N).',
    'công cơ học':'Năng lượng được truyền khi điểm đặt của lực dịch chuyển và lực có thành phần dọc theo chuyển dời.',
    'bảo toàn':'Tổng giá trị của đại lượng đang xét không thay đổi khi thỏa mãn các điều kiện của định luật.',
    'công suất':'Tốc độ thực hiện công hay truyền năng lượng. Một oát tương ứng một jun mỗi giây.',
    'động năng':'Năng lượng do vật chuyển động. Gấp đôi tốc độ thì động năng tăng gấp bốn nếu khối lượng không đổi.',
    'thế năng':'Năng lượng gắn với vị trí hoặc cấu hình của hệ, chẳng hạn độ cao so với mốc đã chọn.',
    'cơ năng':'Tổng động năng và thế năng của vật trong bài toán đang xét.',
    'hao phí':'Phần năng lượng đầu vào không phục vụ mục đích mong muốn, ví dụ nhiệt tỏa ra từ động cơ.',
    'hiệu suất':'Phần năng lượng có ích so với toàn bộ năng lượng cung cấp, thường tính theo phần trăm.',
    'động lượng':'Vectơ bằng khối lượng nhân với vận tốc của vật, có đơn vị kg·m/s.',
    'xung lượng':'Tác dụng tích lũy của lực theo thời gian. Xung lượng của hợp lực bằng độ biến thiên động lượng.',
    'hệ kín':'Hệ có tổng ngoại lực bằng 0 hoặc có thể bỏ qua tác động của ngoại lực trong thời gian xét.',
    'va chạm mềm':'Va chạm khiến các vật dính vào nhau và chuyển động cùng vận tốc ngay sau đó.',
    'va chạm đàn hồi':'Va chạm mà tổng động năng của hệ trước và sau va chạm bằng nhau.',
    'radian':'Đơn vị góc. Góc ở tâm bằng 1 rad khi độ dài cung bằng bán kính.',
    'chu kì':'Thời gian để vật thực hiện một vòng hay lặp lại một chu trình.',
    'tần số':'Số chu trình hoàn thành trong một giây. Một vòng mỗi giây tương ứng 1 Hz.',
    'hướng tâm':'Hướng từ vị trí của vật vào tâm quỹ đạo tròn.',
    'biến dạng đàn hồi':'Sự thay đổi hình dạng hoặc kích thước có thể mất đi sau khi ngừng tác dụng lực.',
    'độ cứng':'Đại lượng cho biết cần lực lớn đến đâu để làm lò xo biến dạng một đơn vị chiều dài trong miền tuyến tính.',
    'khối lượng riêng':'Khối lượng của một đơn vị thể tích chất, thường đo bằng kg/m³.',
    'áp suất':'Độ lớn của lực ép vuông góc trên một đơn vị diện tích. Đơn vị SI là pascal (Pa).',
}
_MATCH=re.compile(r'(?<!\w)('+'|'.join(map(re.escape,sorted(WORDS,key=len,reverse=True)))+r')(?!\w)',re.I)


def link_terms(markup):
    seen=set()
    def term(m):
        key=m[0].lower()
        if key in seen or key not in WORDS or len(seen)>=7:
            return m[0]
        seen.add(key)
        return f'<u class="term" tabindex="0" role="button" data-meaning="{escape(WORDS[key])}">{m[0]}</u>'
    # Called only for the escaped, bundled textbook. Editable copies keep explicit definitions.
    chunks=re.split(r'(<[^>]*>)',markup)
    for i in range(0,len(chunks),2):
        chunks[i]=_MATCH.sub(term,chunks[i])
    return ''.join(chunks)
