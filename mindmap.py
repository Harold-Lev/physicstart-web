"""Sơ đồ Vật lí 10. Vector geometry is local, with real text, links and no external requests."""
from html import escape as esc
from functools import lru_cache

# x and y are the top centre of each branch. Curves start behind the central drawing.
BRANCHES = [
    (800, 16, '#15735e', '#a3ecd2', 'M790 491 Q754 410 782 350',
     'Mở đầu', 'Quan sát, dự đoán, kiểm tra', 'Đo nhiều lần rồi lấy trung bình', 'A = Ā ± ΔA'),
    (1330, 16, '#225eaa', '#a9d8ff', 'M886 505 C1056 445 969 190 1125 169',
     'Động học', 'Tốc độ cho biết nhanh hay chậm', 'Gia tốc cho biết vận tốc đổi ra sao', 'a_tb = Δv / Δt'),
    (1330, 390, '#b94834', '#ffb4a0', 'M920 562 C1007 556 1062 536 1125 544',
     'Động lực học', 'Hợp lực làm thay đổi vận tốc', 'Mômen đo tác dụng làm quay', 'ΣF⃗ = ma⃗     •     M = Fd'),
    (1330, 764, '#92500c', '#ffd37a', 'M911 636 C1032 679 971 899 1125 917',
     'Năng lượng & công', 'Lực sinh công, truyền năng lượng', 'Công suất đo tốc độ sinh công', 'A = Fs cos α     •     P = A / t'),
    (270, 764, '#873c83', '#f3b7ed', 'M691 637 C564 698 649 891 474 917',
     'Động lượng', 'Cùng hướng với vận tốc', 'Hệ kín bảo toàn tổng động lượng', 'p⃗ = mv⃗     •     Δp⃗ = F⃗Δt'),
    (270, 390, '#5750af', '#c5c3ff', 'M679 575 C604 576 552 527 473 544',
     'Chuyển động tròn đều', 'Vận tốc tiếp tuyến với quỹ đạo', 'Gia tốc hướng vào tâm', 'v = ωr     •     a_ht = v²/r'),
    (270, 16, '#106d85', '#93e1ea', 'M698 508 C540 449 633 197 473 169',
     'Biến dạng & áp suất', 'Lò xo chống lại biến dạng', 'Càng xuống sâu, áp suất càng lớn', 'F_đh = k|Δℓ|     •     Δp = ρgΔh'),
]
NUM = ('I','II','III','IV','V','VI','VII')

# Seven hand-drawn physics illustrations, each in a local 220 × 120 view.
SKETCHES = (
"""<g transform="rotate(-10 110 76)">
<path fill="#ffdb67" d="M22 57h176v38H22z"/>
<path d="M28 58v19m12-19v10m12-10v10m12-10v19m12-19v10m12-10v10m12-10v19m12-19v10m12-10v10m12-10v19m12-19v10m12-10v10m12-10v19m12-19v10m12-10v10" stroke-width="2.4"/>
<path stroke="#e59342" d="M29 87h161"/></g>
<g transform="rotate(11 112 62)">
<rect x="103" y="9" width="16" height="23" rx="4" fill="#80c9ad"/>
<rect x="98" y="6" width="26" height="11" rx="3" fill="#45ba95"/>
<path d="M139 34l9-10 10 9-10 12" fill="#ff9571"/>
<circle cx="111" cy="68" r="44" fill="#49c6a2"/>
<circle cx="111" cy="68" r="35" fill="#fffefa"/>
<path d="M111 39v6m29 23h-6m-23 29v-6M82 68h6m3-20 3 3m37 37-3-3m-37 3 3-3"/>
<path d="M111 68l17-20" stroke="#e23d39" stroke-width="5"/>
<circle cx="111" cy="68" r="4" fill="#e23d39"/></g>
<path d="M42 18v22M31 29h22M176 17v12m-6-6h12" stroke="#218263"/>""",
"""<path d="M9 63h36M19 74h15M3 85h23" stroke="#2e7fca"/>
<path d="M33 102h173M17 109h44M144 111h38" stroke="#8799af" stroke-width="3"/>
<path d="M46 70L62 64 82 37Q88 30 115 31Q139 30 146 38L166 61Q195 61 199 77L198 90H38Q32 78 46 70Z" fill="#fe6d59"/>
<path d="M74 62L91 40 109 40V62ZM119 40H135L153 62H119Z" fill="#cfedff"/>
<path d="M91 52l6-7m30 12 8-9" stroke="white"/>
<path d="M40 82Q111 85 192 82" stroke="#dc3a42"/>
<path d="M117 70h11M184 70h11v8h-11z" fill="#ffdb55"/>
<g fill="#435873"><circle cx="71" cy="88" r="16"/><circle cx="164" cy="88" r="16"/></g>
<g fill="#eef5fa"><circle cx="71" cy="88" r="7"/><circle cx="164" cy="88" r="7"/></g>
<path d="M61 16h123m-14-9 14 9-14 9" stroke="#2476ba" stroke-width="5"/>""",
"""<path d="M15 102h190M57 111h56" stroke="#8b99a8"/>
<path fill="#ffbb67" d="M57 42l65 1 1 58-66-1Z"/>
<path fill="#ea8756" d="M122 43l17-10 1 56-17 12Z"/>
<path fill="#ffe3a4" d="M57 42l16-10 66 1-17 10Z"/>
<path d="M64 51l51 40m0-40L64 91" stroke="#c86c39" stroke-width="6"/>
<path d="M64 51l51 40m0-40L64 91" stroke="#ffe2a5" stroke-width="3"/>
<path d="M26 61h20M9 72h27M20 84h20" stroke="#e16144"/>
<path d="M141 65H207m-14-10 14 10-14 10" stroke="#e04736" stroke-width="6"/>
<text x="174" y="52" text-anchor="middle" font-size="26" stroke="none" fill="#ac3024" font-family="DejaVu Sans">F</text>
<path d="M91 21V8M73 23l-6-10m42 10 6-10" stroke="#f0981e"/>""",
"""<path d="M88 79C85 65 71 64 71 42A39 37 0 1 1 149 42C149 63 134 67 132 79Z" fill="#ffda4e"/>
<path d="M85 41q1-17 19-22" stroke="#fffbed" stroke-width="8"/>
<path d="M105 80l-8-32 13 11 12-11-7 32" fill="none" stroke="#8d440e" stroke-width="3"/>
<path d="M95 95q15 34 31 0" fill="#6e89a0"/>
<rect x="88" y="78" width="44" height="21" rx="7" fill="#aecce4"/>
<path d="M90 89l40-3"/>
<path d="M24 43l27 3M40 8l16 13M39 83l17-11M177 10l-15 13M169 46l28-3M162 73l18 11" stroke="#eda425" stroke-width="6"/>
<path d="M27 94l4 9 9 3-9 3-4 9-3-9-9-3 9-3Zm162-35 3 6 6 2-6 2-3 7-3-7-6-2 6-2Z" fill="#ffd043" stroke-width="2"/>""",
"""<path stroke="#ccabce" d="M16 103h188M33 111h20m87-1h46"/>
<circle cx="71" cy="69" r="34" fill="#fc7364"/><circle cx="149" cy="69" r="34" fill="#7688f6"/>
<path d="M49 64q3-13 16-16M127 64q3-13 16-16" stroke-width="7" stroke="white"/>
<path d="M53 88q18 13 36-2" stroke="#c4464b" stroke-width="4"/>
<path d="M131 88q18 13 36-2" stroke="#4653bb" stroke-width="4"/>
<path d="M12 28h55L55 19m0 18 12-9" stroke="#d94549" stroke-width="5"/>
<path d="M208 28h-55l12-9m0 18-12-9" stroke="#535fce" stroke-width="5"/>
<path d="M90 21l13 22-2-32 12 22 12-24-5 32 14-17" fill="#ffda44" stroke-width="2.4"/>
<path d="M16 69h9M8 79h19M194 69h12M192 79h19" stroke="#ba7eba"/>""",
"""<circle cx="103" cy="65" r="46" stroke="#6d65d3" stroke-dasharray="8 7"/>
<path d="M103 19H179m-12-9 12 9-12 9" stroke="#318471" stroke-width="5"/>
<path d="M103 19V59m-7-9 7 9 7-9" stroke="#e25e49" stroke-width="4"/>
<circle cx="103" cy="65" r="5" fill="#293445" stroke="none"/>
<circle cx="103" cy="19" r="12" fill="#ffca35"/>
<path stroke="#6d65d3" d="M121 107l-10 3 7 6M58 49l-1 12 11-6"/>
<g font-family="DejaVu Sans" font-size="21" stroke="none" font-weight="bold"><text x="187" y="26" fill="#22755f">v</text>
<text x="113" y="49" fill="#b63824">a</text><text x="84" y="82" fill="#39355f" font-size="17">O</text></g>
<path stroke="#ecad2d" d="M38 22v18M29 31h18M172 82v15M165 90h14"/>""",
"""<path d="M15 11h75" stroke-width="6"/><path d="M24 10l6-7m8 7 6-7m8 7 6-7m8 7 6-7" stroke-width="2"/>
<path d="M52 12v6l-17 6 34 8-34 8 34 8-34 8 17 5v11" stroke="#1b7797" stroke-width="5"/>
<rect x="31" y="72" width="42" height="34" rx="6" fill="#ffbe58"/>
<path d="M42 82v13m21-13v13" stroke="#ffecc5"/>
<path d="M112 24l6 83h72l5-83" fill="#ebfaff"/>
<path d="M115 45q9-8 21 0t21 0t20 0t16 0l-4 61h-70z" stroke="none" fill="#74d3f2"/>
<path d="M112 24l6 83h72l5-83M105 20h14m69 0h14"/>
<g stroke="#236fb2" stroke-width="4"><path d="M118 58H102m6-5-6 5 6 5M118 89H86m7-6-7 6 7 6"/></g>
<path stroke="#fff" stroke-width="4" d="M127 52l3 42"/><circle cx="171" cy="68" r="6" fill="#cdf6ff" stroke="#2c9abc" stroke-width="2"/>
<circle cx="153" cy="87" r="4" fill="#cdf6ff" stroke="#2c9abc" stroke-width="2"/>""",
)

# The ball moves to the right. Its horizontal velocity is unchanged at the apex.
EXAMPLE = """
<g transform="translate(800 908) rotate(-1)" stroke-width="3" stroke="#363638" stroke-linejoin="round" stroke-linecap="round">
<path d="M-218-120Q-34-128 219-119L221 164Q-26 171-218 166Z" fill="#e2d9be" stroke="none"/>
<path d="M-224-127Q-34-135 212-126L215 156Q-26 164-225 158Z" fill="#fff6c9"/>
<path d="M-50-143L55-146 58-111-48-109Z" fill="#ffcb6b" stroke="#bc8648" stroke-width="1.5"/>
<g text-anchor="middle" fill="#323239" stroke="none">
<text y="-69" font-size="32" font-weight="bold">Ném xiên một quả bóng</text>
<text y="-32" font-size="26">Ở đỉnh, vận tốc nằm ngang.</text>
<text y="127" font-size="24">Trọng lực luôn hướng xuống.</text></g>
<path d="M-176 85Q-7-92 162 85" fill="none" stroke="#627584" stroke-dasharray="6 10"/>
<path d="M-177 85h339" stroke="#baab71" stroke-width="2.5"/>
<g fill="#ff864a"><circle cx="-175" cy="84" r="11"/><circle cx="-7" cy="-3.5" r="13"/><circle cx="161" cy="84" r="11"/></g>
<path d="M9-3.5h62l-11-7m11 7-11 7" fill="none" stroke="#197665" stroke-width="5"/>
<path d="M-7 13V67l-8-10m8 10 8-10" fill="none" stroke="#ca452d" stroke-width="5"/>
<g font-size="25" font-family="DejaVu Sans" stroke="none"><text x="81" y="5" fill="#0c6a5a">v</text>
<text x="5" y="56" fill="#ab3223">P</text></g>
</g>"""

CENTER = """
<g transform="translate(800 564)" stroke-linecap="round" stroke-linejoin="round">
<path d="M-145-36Q-185-105-85-100Q-49-162 20-119Q96-143 108-81Q183-79 159-9Q206 57 123 77Q116 142 36 110Q-37 155-83 102Q-176 122-161 51Q-203 13-145-36Z" fill="#e8ab35" stroke="#362a26" stroke-width="4"/>
<path d="M-151-44Q-191-113-91-108Q-55-170 14-127Q90-151 102-89Q177-87 153-17Q200 49 117 69Q110 134 30 102Q-43 147-89 94Q-182 114-167 43Q-209 5-151-44Z" fill="#ffdf61" stroke="#362a26" stroke-width="4"/>
<g transform="translate(-5 -64)" stroke="#2d3443" stroke-width="3.3" fill="none">
<ellipse rx="58" ry="19" transform="rotate(-9)"/><ellipse rx="58" ry="19" transform="rotate(51)"/>
<ellipse rx="58" ry="19" transform="rotate(111)"/>
<circle cx="-56" cy="8" r="7" fill="#52bcf6"/>
<circle cx="32" cy="38" r="7" fill="#fc6650"/>
<circle cx="22" cy="-50" r="7" fill="#6bd2b3"/>
<circle r="19" fill="white"/><path d="M-7-4v4M7-4v4m-12 6q5 6 10 0"/></g>
<g text-anchor="middle" fill="#28232b">
<text x="-6" y="36" font-size="62" stroke="#28232b" stroke-width="1.1">VẬT LÍ 10</text>
<path d="M-106 50q94-5 208 0" stroke="#c36b25" fill="none" stroke-width="4"/>
<text x="-4" y="84" font-size="25">7 chương · 34 bài</text></g>
<g fill="#ffca35" stroke="#563c30" stroke-width="3">
<path d="M-197-110l6 20 19 6-19 6-6 20-6-20-19-6 19-6Z"/>
<path d="M194 40l5 16 16 5-16 5-5 16-5-16-16-5 16-5Z"/>
<path d="M103-157l4 11 11 4-11 4-4 11-4-11-11-4 11-4Z"/></g>
</g>"""


def branch(index, row):
    x,y,color,pastel,_,title,l1,l2,law=row
    twigs = ''
    for j, line in enumerate((l1,l2,law)):
        base = 225 + 46*j
        twigs += f'<path d="M-207 {base-37}q0 29 29 29" fill="none" stroke="{color}" stroke-width="3.5"/>'
        twigs += f'<circle cx="-178" cy="{base-8}" r="6" fill="{color}"/>'
        if j==2:
            face = f'font-family="PhysicSymbols,DejaVu Sans,Arial,sans-serif" font-size="23" fill="{color}"'
        else:
            face = 'font-size="27" fill="#282932"'
        if j==2 and '⃗' in line:
            # Discrete vector arrows do not drift when a device substitutes its math font.
            left=-161
            for letter in line:
                if letter=='⃗':
                    twigs+=f'<path d="M{left-15} {base-20}h13l-4-3m4 3-4 3" stroke="{color}" fill="none" stroke-width="1.7"/>'
                elif letter==' ':
                    left+=6
                else:
                    width=23 if letter=='m' else 18
                    twigs+=f'<text x="{left+width/2}" y="{base}" text-anchor="middle" {face}>{esc(letter)}</text>'
                    left+=width
            continue
        label = esc(line)
        for sub in ('tb', 'ht', 'đh'):
            label = label.replace('_' + sub, f'<tspan dy="5" font-size="16">{sub}</tspan><tspan dy="-5"> </tspan>')
        twigs += f'<text x="-161" y="{base}" {face}>{label}</text>'
    return f"""
<a href="#on-{index}" class="map-branch" aria-label="Ôn chương {NUM[index-1]} · {esc(title)}">
<g transform="translate({x} {y})">
<rect class="hit" x="-232" y="0" width="469" height="342" rx="30" fill="white" fill-opacity="0"/>
<g transform="translate(-110 0)" stroke="#30343d" stroke-width="3.7" fill="none"
stroke-linejoin="round" stroke-linecap="round">{SKETCHES[index-1]}</g>
<path d="M-207 159L-207 280" stroke="{color}" stroke-width="3.5" fill="none"/>
<path d="M-208 130Q12 126 207 130L202 141 213 152 206 167 209 182Q-26 189-214 184Z" fill="{pastel}"/>
<circle cx="-187" cy="156" r="31" fill="{color}" stroke="#25282e" stroke-width="3"/>
<text x="-187" y="166" text-anchor="middle" font-size="26" fill="#fff">{NUM[index-1]}</text>
<text x="23" y="168" text-anchor="middle" stroke-width=".8" stroke="#232734" fill="#232734" font-size="35">{esc(title)}</text>
{twigs}</g></a>"""


@lru_cache(maxsize=1)
def poster():
    lines = ''.join(f'<path d="{row[4]}" stroke="{row[2]}" stroke-width="10" stroke-linecap="round" fill="none"/>' for row in BRANCHES)
    nodes = ''.join(branch(i,row) for i,row in enumerate(BRANCHES,1))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" class="ps-diagram" tabindex="0" width="1600" height="1120"
      viewBox="0 0 1600 1120" font-family="PhysicInk,PhysicStart Ink,Arial,sans-serif"
      aria-label="Sơ đồ tư duy Vật lí 10 gồm bảy nhánh, mỗi nhánh mở phần ôn tập của một chương">
      <defs><pattern id="map-dots" width="25" height="25" patternUnits="userSpaceOnUse">
        <circle cx="12" cy="12" r="1.35" fill="#deddd6"/></pattern></defs>
      <rect width="1600" height="1120" fill="#fffef9"/><rect width="1600" height="1120" fill="url(#map-dots)"/>
      {lines}{CENTER}{EXAMPLE}{nodes}</svg>"""


# Keys match the stable lesson numbers in theory.BOOK.
RECAP = {
    1: 'Từ một hiện tượng, đặt câu hỏi, nêu dự đoán rồi dùng thí nghiệm để kiểm tra. Nếu kết quả trái dự đoán, hãy xem lại giả thuyết và cách đo.',
    2: 'Đọc kí hiệu cảnh báo và kiểm tra dụng cụ trước khi dùng. Ngắt nguồn điện trước khi đổi cách mắc mạch và báo ngay cho giáo viên khi có sự cố.',
    3: 'Lấy trung bình các lần đo. Cộng sai số ngẫu nhiên trung bình với sai số dụng cụ để được ΔA. Ghi **A = A_tb ± ΔA** kèm đơn vị.',
    4: 'Quãng đường là toàn bộ chiều dài bạn đã đi. Độ dịch chuyển là vectơ nối điểm đầu với điểm cuối. Đi một vòng về chỗ cũ thì độ dịch chuyển bằng 0.',
    5: 'Tốc độ trung bình bằng quãng đường chia cho thời gian. Trên một trục, vận tốc trung bình **v_tb = Δx/Δt** có dấu cho biết chiều. Cần nói rõ vật mốc.',
    6: 'Đo khoảng cách giữa hai cổng quang và thời gian vật đi từ cổng này đến cổng kia. Chia khoảng cách cho thời gian để tìm tốc độ trung bình trên đoạn thẳng đó.',
    7: 'Trên đồ thị độ dịch chuyển theo thời gian, độ dốc của một đoạn thẳng cho biết vận tốc. Đoạn nằm ngang ứng với đứng yên, đoạn đi xuống ứng với chuyển động theo chiều âm.',
    8: 'Gia tốc cho biết vận tốc thay đổi nhanh thế nào. Trên một trục, **a_tb = Δv/Δt** có đơn vị m/s². Khi gia tốc ngược chiều vận tốc, vật chậm dần.',
    9: 'Chọn chiều dương trước khi tính. Với gia tốc không đổi, **v = v₀ + at** và độ dịch chuyển **d = v₀t + at²/2**.',
    10: 'Rơi tự do là rơi chỉ dưới tác dụng của trọng lực. Thả từ trạng thái nghỉ thì sau thời gian t, tốc độ **v = gt** và quãng đường rơi **h = gt²/2**.',
    11: 'Thả vật từ độ cao h, đo thời gian rơi t rồi tính **g = 2h/t²**. Lặp lại phép đo và so sánh với giá trị gần 9,8 m/s².',
    12: 'Bỏ qua lực cản, vật ném xiên chuyển động đều theo phương ngang và có gia tốc g hướng xuống. Tại đỉnh chỉ thành phần vận tốc thẳng đứng bằng 0.',
    13: 'Cộng lực theo quy tắc vectơ, có thể tách từng lực theo hai trục vuông góc. Chất điểm cân bằng khi tổng các vectơ lực bằng 0.',
    14: 'Khi hợp lực bằng 0, vật đang đứng yên sẽ đứng yên, vật đang chuyển động sẽ tiếp tục đi thẳng đều. Đó là quán tính.',
    15: 'Gia tốc cùng hướng với hợp lực. Độ lớn **a = F_hợp/m** cho thấy cùng một lực đẩy tổng cộng, xe nặng hơn tăng tốc chậm hơn.',
    16: 'Bạn đẩy tường, tường cũng đẩy bạn. Hai lực này cùng độ lớn, ngược chiều và tác dụng lên hai vật khác nhau nên không triệt tiêu nhau trên một vật.',
    17: 'Trọng lực hướng thẳng đứng xuống, có độ lớn **P = mg**. Dây căng kéo vật dọc theo dây, hướng từ vật về phía dây.',
    18: 'Ma sát nghỉ ngăn hai mặt trượt lên nhau. Khi đã trượt, lực ma sát trượt ngược chiều trượt tương đối và có độ lớn **F_ms = μN**, với N là độ lớn phản lực pháp tuyến.',
    19: 'Lực cản ngược chiều chuyển động tương đối với môi trường. Lực nâng khí động học vuông góc với dòng khí tương đối. Lực đẩy Archimedes bằng trọng lượng phần chất lưu bị vật chiếm chỗ.',
    20: 'Chọn vật cần xét, vẽ các lực tác dụng lên chính vật đó, chọn trục rồi chiếu định luật II Newton lên từng trục. Kiểm tra dấu và đơn vị của kết quả.',
    21: 'Đẩy cửa xa bản lề sẽ dễ hơn. Mômen **M = Fd** với d là khoảng cách vuông góc từ trục đến giá của lực. Vật rắn cân bằng khi cả tổng lực và tổng mômen đều bằng 0.',
    22: 'Dùng lực kế kiểm tra quy tắc hình bình hành cho hai lực đồng quy. Hai lực song song cùng chiều có hợp lực **F = F₁ + F₂**, với giá nằm gần lực lớn hơn.',
    23: 'Lực không đổi sinh công **A = Fs cos α** trên đoạn thẳng s. Góc α nằm giữa lực và hướng chuyển động. Lực vuông góc với chuyển động không sinh công. Đơn vị công là jun (J).',
    24: 'Công suất trung bình **P = A/t** cho biết lượng công thực hiện trong một giây. Cùng nâng một kiện hàng lên cùng độ cao, máy nâng nhanh hơn có công suất hữu ích lớn hơn.',
    25: 'Vật chuyển động có động năng **W_đ = mv²/2**. Gần mặt đất, thế năng trọng trường **W_t = mgh** phụ thuộc độ cao h so với mốc đã chọn.',
    26: 'Khi vật chỉ chịu trọng lực, cơ năng **W = W_đ + W_t** không đổi. Vật lên cao thì thế năng tăng bao nhiêu, động năng giảm bấy nhiêu.',
    27: 'Một phần năng lượng đầu vào có thể tỏa thành nhiệt. Hiệu suất **H = (E_ích/E_vào) × 100%** cho biết phần năng lượng dùng được cho mục đích mong muốn.',
    28: 'Động lượng cùng hướng vận tốc, có độ lớn **p = mv**, đơn vị kg·m/s. Xung lượng của hợp lực bằng độ biến thiên động lượng. Trong công thức trên sơ đồ, F là hợp lực trung bình trong thời gian Δt. Khi bắt bóng, lùi tay giúp tăng thời gian hãm và giảm lực trung bình.',
    29: 'Nếu tổng ngoại lực bằng 0, tổng động lượng vectơ trước và sau va chạm bằng nhau. Khi hai vật dính vào nhau, chúng có cùng vận tốc sau va chạm nhưng động năng có thể giảm.',
    30: 'Cân hai xe, đo vận tốc trước và sau va chạm. Quy ước cùng một chiều dương cho cả hai xe rồi so sánh tổng động lượng ở hai thời điểm, có tính đến sai số đo.',
    31: 'Chu kì T là thời gian đi một vòng. Tần số **f = 1/T** là số vòng mỗi giây. Tốc độ góc **ω = 2π/T** và tốc độ dài **v = ωr** với r là bán kính.',
    32: 'Vận tốc đổi hướng liên tục nên có gia tốc hướng tâm **a_ht = v²/r**. Hợp lực hướng vào tâm có độ lớn **F_ht = mv²/r**. Khi xe vào cua trên đường ngang, ma sát nghỉ có thể đảm nhiệm vai trò này.',
    33: 'Kéo hoặc nén làm lò xo đổi chiều dài. Trong giới hạn tuân theo định luật Hooke, lực đàn hồi chống lại biến dạng và có độ lớn **F_đh = k|Δℓ|**, với k là độ cứng tính bằng N/m.',
    34: 'Khối lượng riêng **ρ = m/V** cho biết khối lượng trong một đơn vị thể tích. Áp suất là lực ép vuông góc trên một đơn vị diện tích. Trong chất lỏng đứng yên có ρ không đổi, xuống sâu thêm Δh thì áp suất tăng **Δp = ρgΔh**.',
}

EXAMPLES = (
    ('Đo chiều dài bút chì', 'Ba lần đo được 9,9 cm, 10,0 cm và 10,1 cm. Giá trị trung bình là **(9,9 + 10,0 + 10,1)/3 = 10,0 cm**. Vẫn cần tính sai số để ghi kết quả đo.'),
    ('Bóng lên tới đỉnh có dừng lại không?', 'Ném xiên một quả bóng với vận tốc ban đầu 6 m/s theo phương ngang và 10 m/s hướng lên. Bỏ qua lực cản, lấy g = 10 m/s². Sau 1 s, **v_y = 10 − 10 × 1 = 0 m/s**, nhưng bóng vẫn bay ngang với tốc độ 6 m/s.'),
    ('Vì sao bóng vẫn đổi hướng ở đỉnh?', 'Bỏ qua lực cản, quả bóng khối lượng 0,2 kg chỉ chịu trọng lực **P = 0,2 × 10 = 2 N** hướng xuống. Ngay cả ở đỉnh, gia tốc vẫn là **a = 2/0,2 = 10 m/s²** hướng xuống.'),
    ('Động năng của quả bóng đi đâu?', 'Quả bóng 0,2 kg lên cao thêm 5 m. Thế năng tăng **ΔW_t = 0,2 × 10 × 5 = 10 J**. Bỏ qua lực cản, động năng giảm 10 J. Ở đỉnh, bóng vẫn bay ngang nên còn động năng.'),
    ('Hai xe dính vào nhau', 'Xe 1 kg đi sang phải với tốc độ 4 m/s, va vào xe 1 kg đứng yên. Bỏ qua xung lượng ngoại lực trong lúc va chạm. Sau khi dính nhau, hai xe cùng đi sang phải với tốc độ **v = (1 × 4 + 1 × 0)/(1 + 1) = 2 m/s**.'),
    ('Điểm trên vành bánh xe', 'Một bánh xe bán kính 0,5 m quay đều quanh trục cố định. Điểm trên vành có tốc độ 2 m/s. Gia tốc của điểm đó hướng về tâm và có độ lớn **a_ht = 2²/0,5 = 8 m/s²**.'),
    ('Lò xo và cột nước', 'Lò xo có k = 100 N/m, dãn 2 cm trong miền đàn hồi tuyến tính thì **F_đh = 100 × 0,02 = 2 N**. Trong nước đứng yên, lặn sâu thêm 1 m thì áp suất tăng **Δp = 1 000 × 10 × 1 = 10 000 Pa**.'),
)


@lru_cache(maxsize=2)
def render_map(offline=False):
    from theory import BOOK, CHAPTERS, inline
    from lessons import url
    parts = []
    for i, (chapter, example) in enumerate(zip(CHAPTERS, EXAMPLES), 1):
        nums = [n for n, (ch, _, _) in BOOK.items() if ch == i-1]
        entries = []
        for n in nums:
            target = f'#doc-{n}' if offline else url('theory', b=n)
            entries.append(f'<li><a href="{target}">Bài {n} · {esc(BOOK[n][1])}</a>'
                           f'<p>{inline(RECAP[n])}</p></li>')
        parts.append(f"""
        <details class="map-notes" id="on-{i}">
        <summary><span>{esc(chapter)}</span> <small>Bài {nums[0]}–{nums[-1]}</small></summary>
        <div class="map-example"><h3>{esc(example[0])}</h3><p>{inline(example[1])}</p></div>
        <ul>{''.join(entries)}</ul><a href="#so-do">↑ Về sơ đồ</a></details>""")
    return f"""
    <section id="so-do" aria-labelledby="map-title">
      <h2 id="map-title">Sơ đồ tư duy Vật lí 10</h2>
      <p>Chọn một nhánh để xem ví dụ và ôn từng bài. Khi phóng to, kéo sơ đồ để xem phần bên cạnh.</p>
      <div class="map-viewer" id="map-viewer">
        <div class="map-bar" role="group" aria-label="Điều khiển sơ đồ">
          <button type="button" id="map-out" aria-label="Thu nhỏ" title="Thu nhỏ (−)">−</button>
          <output id="map-percent" aria-label="Mức phóng to" aria-live="polite">100%</output>
          <button type="button" id="map-in" aria-label="Phóng to" title="Phóng to (+)">+</button>
          <button type="button" id="map-fit" title="Đưa về vừa khung (0)">Vừa khung</button>
          <button type="button" id="map-wide" aria-pressed="false">Mở rộng</button>
        </div>
        <div class="map-stage">{poster()}</div>
      </div>
      <p class="fine map-tip">Dùng hai ngón tay để thu phóng hoặc bấm + và −. Bấm “Vừa khung” để xem lại toàn bộ.</p>
      <h3>Ôn nhanh theo chương</h3>
      {''.join(parts)}
    </section>"""
