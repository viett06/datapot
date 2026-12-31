"""Nội dung giả lập: mọi tên người, công ty, email và con số đều được tạo mới cho bản trình diễn."""

COMPANIES = [
    {"code": "MINHPHAT", "name": "Bán lẻ Minh Phát", "sensitive_terms": ["Minh Phát", "Sao Mai", "Hoa Sen Mart"]},
    {"code": "ANBINH", "name": "Dược phẩm An Bình", "sensitive_terms": ["An Bình", "Kho Bình Dương"]},
]

STAFF = [
    {"key": "assistant", "name": "Phạm Thu Trang", "role": "assistant"},
    {"key": "lecturer", "name": "Vũ Hoàng Nam", "role": "lecturer"},
    {"key": "marketing", "name": "Đỗ Hà My", "role": "marketing"},
    {"key": "minhphat", "name": "Lê Bích Ngọc", "role": "company", "company": "MINHPHAT"},
    {"key": "anbinh", "name": "Trần Quốc Việt", "role": "company", "company": "ANBINH"},
]

# Lớp chưa có share_level là lớp doanh nghiệp đang chờ Nhân sự – Đào tạo chọn mức.
CLASSES = [
    {"code": "PBI-K28", "course_name": "Power BI thực chiến", "days_left": 0, "company": None, "share_level": None},
    {"code": "PBI-K27", "course_name": "Power BI thực chiến", "days_left": -30, "company": None, "share_level": None},
    {"code": "XLS-K31", "course_name": "Excel và Power Query", "days_left": -18, "company": None, "share_level": None},
    {"code": "SQL-K15", "course_name": "SQL cho người làm dữ liệu", "days_left": -40, "company": None,
     "share_level": None},
    {"code": "MP-PBI-01", "course_name": "Power BI cho doanh nghiệp", "days_left": 0, "company": "MINHPHAT",
     "share_level": None},
    {"code": "AB-XLS-02", "course_name": "Excel và Power Query", "days_left": -20, "company": "ANBINH",
     "share_level": "internal"},
]

# stage: empty (chưa nộp bài cuối khóa) | waiting (đã nộp, AI chưa phân tích)
#         | ready (đã có giá trị và lời khen, học viên vào đăng được ngay)
#        | published (đã đi hết luồng, có phản hồi của người đọc).
PROJECTS = [
    {
        "class": "PBI-K28", "student": "Nguyễn Ngọc Lan", "email": "lan.nguyen@example.test",
        "title": "Báo cáo lãi gộp chuỗi quán cà phê", "stage": "waiting",
        "opening": (
            "Bảng Excel nhập tay doanh thu từng ngày của ba quán.\n"
            "Mỗi quán một file riêng, cuối tuần phải chép tay vào file tổng.\n"
            "Chỉ xem được tổng doanh thu, chưa biết món nào lãi."
        ),
        "closing": (
            "Báo cáo Power BI năm trang về doanh thu, giá vốn và lãi gộp.\n"
            "Mô hình tách giá vốn theo từng món nên thấy ngay món bán chạy nhưng lãi mỏng.\n"
            "Dữ liệu ba quán được tự động gộp và làm sạch bằng Power Query, không còn chép tay.\n"
            "Trang cảnh báo tô đỏ những món có lãi gộp dưới 35% để quản lý xem lại công thức.\n"
            "Báo cáo giúp bớt 3 giờ tổng hợp mỗi tuần so với cách làm cũ.\n"
            "Doanh thu tháng gần nhất là 1,2 tỷ đồng, chủ quán là anh Trần Quốc Bảo, số 0912 345 678.\n"
            "Bài học lớn nhất là thống nhất tên món trước khi vẽ biểu đồ."
        ),
    },
    {
        "class": "PBI-K28", "student": "Trần Minh Khôi", "email": "khoi.tran@example.test",
        "title": "Theo dõi đơn giao trễ", "stage": "waiting",
        "opening": (
            "File Excel liệt kê đơn hàng theo ngày, lọc tay để tìm đơn trễ.\n"
            "Không rõ đơn trễ do kho hay do đơn vị vận chuyển."
        ),
        "closing": (
            "Bảng theo dõi đơn giao trễ theo tuyến, theo kho và theo đơn vị vận chuyển.\n"
            "Mỗi đơn được phân nhóm nguyên nhân: kho xuất muộn, giao lại, hoặc sai địa chỉ.\n"
            "Biểu đồ so sánh tỷ lệ trễ của 4 tuyến giúp phát hiện tuyến ngoại thành trễ gấp đôi nội thành.\n"
            "Thời gian tìm nguyên nhân một đơn trễ giảm từ 20 phút còn 2 phút.\n"
            "Mọi con số bấm vào đều xem được danh sách đơn chi tiết."
        ),
    },
    {
        "class": "PBI-K28", "student": "Bùi Khánh Linh", "email": "linh.bui@example.test",
        "title": "Phân tích khách quay lại", "stage": "waiting",
        "opening": "Danh sách khách hàng trong Excel, đếm số lần mua bằng hàm COUNTIF.\nChưa phân biệt khách mới và khách cũ.",
        "closing": (
            "Báo cáo phân nhóm khách theo lần mua gần nhất, tần suất và giá trị đơn.\n"
            "Khách được xếp hạng thành 5 nhóm để biết nên chăm sóc nhóm nào trước.\n"
            "Bảng cohort cho thấy 42% khách mới quay lại trong tháng thứ hai.\n"
            "Nhóm chăm sóc khách hàng dùng danh sách này thay vì gọi lần lượt, giảm một nửa số cuộc gọi, còn 150 cuộc mỗi tuần.\n"
            "Điểm khó nhất là chuẩn hóa số điện thoại trùng giữa các kênh bán."
        ),
    },
    {
        # File bài cuối khóa để nộp thử: infra_demo/bai_mau/bai-cuoi-khoa-bao-chau.docx
        "class": "PBI-K28", "student": "Trịnh Bảo Châu", "email": "chau.trinh@example.test", "title": "", "stage": "empty",
        "opening": "Bảng Excel ghi chi phí quảng cáo từng ngày của ba kênh.\nCuối tháng cộng tay để biết đã chi bao nhiêu.",
        "closing": "",
    },
    {
        "class": "PBI-K27", "student": "Đoàn Mỹ Duyên", "email": "duyen.doan@example.test",
        "title": "Tính lượng nguyên liệu cho bếp", "stage": "published",
        "opening": "Ước lượng nguyên liệu theo trí nhớ của bếp trưởng.\nCuối tuần thường thừa rau mà thiếu thịt.",
        "closing": (
            "Báo cáo Power BI so lượng món bán theo từng thứ trong tuần với nguyên liệu đã nhập.\n"
            "Mỗi món được quy đổi ra định lượng nên biết ngày mai cần nhập bao nhiêu.\n"
            "Bảng cảnh báo tô vàng nguyên liệu sẽ hết hạn trong 2 ngày.\n"
            "Rau phải bỏ đi mỗi tuần giảm từ 18 kg còn 7 kg."
        ),
        "insight": {
            "progress_before": "Ước lượng nguyên liệu theo trí nhớ", "progress_after": "Biết ngày mai cần nhập bao nhiêu mỗi loại",
            "strengths": [
                {"text": "Quy đổi từng món ra định lượng nên số bán được nối thẳng với số cần nhập.",
                 "evidence": "Mỗi món được quy đổi ra định lượng nên biết ngày mai cần nhập bao nhiêu."},
                {"text": "Cảnh báo hạn dùng trước 2 ngày, còn kịp đổi thực đơn.",
                 "evidence": "Bảng cảnh báo tô vàng nguyên liệu sẽ hết hạn trong 2 ngày."},
            ],
            "impact": "Rau phải bỏ đi mỗi tuần giảm từ 18 kg còn 7 kg.",
            "impact_evidence": "Rau phải bỏ đi mỗi tuần giảm từ 18 kg còn 7 kg.",
        },
        "praise": "Duyên bắt đầu từ câu hỏi của bếp chứ không từ biểu đồ, nên báo cáo được dùng ngay.",
        "post": {
            "purpose": "journey", "tone": "friendly", "seconds": 132,
            "web": (
                "Bếp hỏi mai nhập bao nhiêu rau, và mình trả lời được",
                "Trước đây câu hỏi \"mai nhập bao nhiêu rau\" được trả lời bằng trí nhớ. Cuối tuần bếp hay thừa rau mà lại thiếu "
                "thịt, và không ai biết sai ở đâu.\n\n"
                "Mình không bắt đầu bằng biểu đồ. Mình ngồi với bếp để quy đổi từng món ra định lượng, rồi mới nối số món bán "
                "theo từng thứ trong tuần với lượng nguyên liệu đã nhập. Khi hai con số nằm cạnh nhau, câu trả lời tự hiện ra.\n\n"
                "Phần bếp thích nhất lại rất nhỏ: nguyên liệu còn 2 ngày là hết hạn thì được tô vàng, để kịp đổi thực đơn.\n\n"
                "Rau phải bỏ đi mỗi tuần giảm từ 18 kg còn 7 kg. Mình học được là nên hỏi người dùng báo cáo cần quyết định gì, "
                "trước khi mở Power BI."
            ),
            "linkedin": (
                "Từ 18 kg rau bỏ đi mỗi tuần còn 7 kg",
                "18 kg rau bỏ đi mỗi tuần, giờ còn 7 kg.\n\n"
                "Cách làm: quy đổi từng món ra định lượng, rồi so số món bán theo từng thứ với lượng đã nhập. Báo cáo chỉ trả lời "
                "một câu hỏi của bếp: ngày mai nhập bao nhiêu.\n\n"
                "Báo cáo của bạn đang trả lời câu hỏi nào?"
            ),
            "facebook": (
                "Báo cáo đầu tiên mà bếp mở mỗi ngày",
                "Bếp mình từng nhập rau theo trí nhớ. Giờ mở báo cáo là biết mai cần bao nhiêu, rau bỏ đi mỗi tuần từ 18 kg còn "
                "7 kg."
            ),
        },
        "saves": 9, "thanks": [("Hạ", "Quán mình cũng hay thừa rau, để mình thử cách quy đổi này.")],
    },
    {
        "class": "XLS-K31", "student": "Phạm Đức Long", "email": "long.pham@example.test",
        "title": "Đối chiếu bảng công cuối tháng", "stage": "published",
        "opening": "Chép giờ vào, giờ ra của từng người sang bảng lương.\nCuối tháng hai người ngồi dò từng ô.",
        "closing": (
            "Power Query đọc file máy chấm công và gộp theo từng người.\n"
            "Ca đêm được tính đúng ngày nhờ quy tắc tách giờ qua nửa đêm.\n"
            "Những dòng thiếu giờ ra được đưa vào một danh sách riêng để hỏi lại.\n"
            "Chốt bảng công giảm từ 2 ngày còn nửa ngày."
        ),
        "insight": {
            "progress_before": "Chép tay giờ công rồi dò từng ô", "progress_after": "Power Query gộp giờ công, tách sẵn dòng cần hỏi",
            "strengths": [
                {"text": "Tách giờ qua nửa đêm nên ca đêm không bị tính nhầm ngày.",
                 "evidence": "Ca đêm được tính đúng ngày nhờ quy tắc tách giờ qua nửa đêm."},
                {"text": "Dòng thiếu dữ liệu được đưa ra hỏi lại, không tự đoán.",
                 "evidence": "Những dòng thiếu giờ ra được đưa vào một danh sách riêng để hỏi lại."},
            ],
            "impact": "Chốt bảng công cuối tháng giảm từ 2 ngày còn nửa ngày.",
            "impact_evidence": "Chốt bảng công giảm từ 2 ngày còn nửa ngày.",
        },
        "praise": "Long xử lý ca qua đêm rất gọn, đúng chỗ mà nhiều bảng công vẫn tính sai.",
        "post": {
            "purpose": "tips", "tone": "professional", "seconds": 104,
            "web": (
                "Ca đêm từng làm bảng công của tôi sai mỗi tháng",
                "Người vào ca lúc tối và ra ca sáng hôm sau luôn làm bảng công của tôi lệch. Mỗi cuối tháng, hai người phải ngồi dò "
                "từng ô để tìm những dòng như vậy.\n\n"
                "Tôi chuyển việc này sang Power Query. File máy chấm công được đọc thẳng và gộp theo từng người. Với ca đêm, tôi "
                "tách giờ làm tại mốc nửa đêm rồi mới cộng, nên mỗi phần giờ rơi đúng vào ngày của nó.\n\n"
                "Những dòng thiếu giờ ra không bị tự điền. Chúng được đưa vào một danh sách riêng để hỏi lại người trong ca.\n\n"
                "Việc chốt bảng công giảm từ 2 ngày còn nửa ngày. Nếu bảng của bạn cũng hay lệch, hãy kiểm tra các ca qua đêm trước."
            ),
            "linkedin": (
                "Chốt bảng công: từ 2 ngày còn nửa ngày",
                "Bảng công của tôi thường lệch vì ca đêm. Cách sửa là tách giờ làm tại mốc nửa đêm trong Power Query trước khi "
                "cộng.\n\n"
                "Dòng nào thiếu giờ ra thì đưa vào danh sách hỏi lại, không tự đoán. Việc chốt công giảm từ 2 ngày còn nửa ngày."
            ),
            "facebook": (
                "Hết cảnh hai người dò một bảng công",
                "Cuối tháng tôi chỉ còn mất nửa ngày để chốt công, trước đây là 2 ngày. Bí quyết nằm ở cách tách ca đêm."
            ),
        },
        "saves": 6, "thanks": [("Kim Chi", "Nhân sự bên mình đau đầu vì ca đêm, cảm ơn bạn nhiều.")],
    },
    {
        "class": "SQL-K15", "student": "Nguyễn Thảo Vy", "email": "vy.nguyen@example.test",
        "title": "Tìm hội viên sắp nghỉ tập", "stage": "ready",
        "opening": "Đếm hội viên hết hạn bằng bảng tính, mỗi tháng làm lại từ đầu.\nKhông biết ai sắp nghỉ để gọi trước.",
        "closing": (
            "Truy vấn SQL phân nhóm hội viên theo lần tập cuối: trong 7 ngày, trong 30 ngày và hơn 30 ngày.\n"
            "Danh sách hội viên có nguy cơ nghỉ được tạo tự động mỗi thứ Hai.\n"
            "Nhóm chăm sóc gọi đúng 60 người mỗi tuần thay vì gọi cả 400 người.\n"
            "Điểm khó nhất là một người có hai thẻ tập nên bị đếm hai lần.\n"
            "Dữ liệu của Công ty Thể thao Thiên An, quản lý là chị Lê Thu Hằng, số 0987 654 321."
        ),
        "insight": {
            "progress_before": "Đếm hội viên hết hạn bằng bảng tính", "progress_after": "SQL tự tìm hội viên sắp nghỉ mỗi tuần",
            "strengths": [
                {"text": "Phân nhóm theo lần tập cuối nên biết ai cần gọi trước.",
                 "evidence": "Truy vấn SQL phân nhóm hội viên theo lần tập cuối: trong 7 ngày, trong 30 ngày và hơn 30 ngày."},
                {"text": "Xử lý được trường hợp một người có hai thẻ tập.",
                 "evidence": "Điểm khó nhất là một người có hai thẻ tập nên bị đếm hai lần."},
            ],
            "impact": "Nhóm chăm sóc gọi đúng 60 người mỗi tuần thay vì gọi cả 400 người.",
            "impact_evidence": "Nhóm chăm sóc gọi đúng 60 người mỗi tuần thay vì gọi cả 400 người.",
        },
        "praise": "Vy phát hiện lỗi đếm trùng thẻ trước khi viết báo cáo. Thói quen đó rất đáng quý.",
    },
    {
        "class": "PBI-K28", "student": "Nguyễn Thảo Vy", "email": "vy.nguyen@example.test",
        "title": "Báo cáo lấp phòng homestay", "stage": "ready",
        "opening": "Ghi lịch phòng trong sổ tay và file Excel riêng của từng căn.\nChỉ biết tháng đó thu được bao nhiêu.",
        "closing": (
            "Báo cáo Power BI bốn trang về tỷ lệ lấp phòng, giá trung bình và kênh đặt.\n"
            "Mô hình so sánh lãi sau phí của từng kênh nên thấy kênh đông khách nhất không phải kênh lãi nhất.\n"
            "Lịch trống của 12 căn được gộp tự động mỗi sáng.\n"
            "Báo cáo giúp bớt 4 giờ tổng hợp mỗi tuần.\n"
            "Doanh thu quý gần nhất là 860 triệu đồng, chủ nhà là anh Đặng Quốc Huy, huy@homestay.example.\n"
            "Bài học lớn nhất là chốt cách tính một đêm trống trước khi viết công thức."
        ),
        "insight": {
            "progress_before": "Sổ tay và mỗi căn một file Excel", "progress_after": "Báo cáo Power BI bốn trang cho 12 căn",
            "strengths": [
                {"text": "So lãi sau phí của từng kênh, không dừng ở số lượt đặt.",
                 "evidence": "Mô hình so sánh lãi sau phí của từng kênh nên thấy kênh đông khách nhất không phải kênh lãi nhất."},
                {"text": "Lịch trống được gộp tự động nên không phải hỏi từng căn.",
                 "evidence": "Lịch trống của 12 căn được gộp tự động mỗi sáng."},
            ],
            "impact": "Bớt 4 giờ tổng hợp mỗi tuần.",
            "impact_evidence": "Báo cáo giúp bớt 4 giờ tổng hợp mỗi tuần.",
        },
        "praise": "Em tính lãi sau phí từng kênh, chỗ này nhiều người đi làm lâu năm vẫn bỏ qua.",
    },
    {
        "class": "SQL-K15", "student": "Hoàng Gia Huy", "email": "huy.hoang@example.test",
        "title": "Tự động hóa báo cáo tồn kho", "stage": "published",
        "opening": "Xuất file tồn kho từ phần mềm rồi lọc tay trong Excel.\nMỗi sáng mất 45 phút mới có danh sách hàng sắp hết.",
        "closing": (
            "Bộ câu truy vấn SQL tính tồn kho theo ngày cho từng mã hàng.\n"
            "Hàm cửa sổ giúp so sánh tồn hôm nay với trung bình 14 ngày để phát hiện mã sắp hết.\n"
            "Lịch chạy tự động gửi danh sách trước 7 giờ sáng.\n"
            "Mỗi sáng rút ngắn từ 45 phút xuống 5 phút kiểm tra."
        ),
        "insight": {
            "progress_before": "Lọc tay file tồn kho mỗi sáng", "progress_after": "Truy vấn SQL chạy tự động trước giờ làm",
            "strengths": [
                {"text": "Dùng hàm cửa sổ để so tồn hôm nay với trung bình 14 ngày.",
                 "evidence": "Hàm cửa sổ giúp so sánh tồn hôm nay với trung bình 14 ngày để phát hiện mã sắp hết."},
                {"text": "Lịch chạy tự động nên không phụ thuộc ai mở máy.",
                 "evidence": "Lịch chạy tự động gửi danh sách trước 7 giờ sáng."},
            ],
            "impact": "Danh sách hàng sắp hết có sẵn mỗi sáng, từ 45 phút xuống còn 5 phút kiểm tra.",
            "impact_evidence": "Mỗi sáng rút ngắn từ 45 phút xuống 5 phút kiểm tra.",
        },
        "praise": "Huy không chỉ viết truy vấn đúng, em còn nghĩ tới người nhận báo cáo lúc 7 giờ sáng.",
        "post": {
            "purpose": "tips", "tone": "friendly", "seconds": 118,
            "web": (
                "Danh sách hàng sắp hết, có sẵn trước 7 giờ sáng",
                "Mỗi sáng mình từng mất 45 phút xuất file, lọc và tô màu chỉ để trả lời một câu: hôm nay mã nào sắp hết?\n\n"
                "Trong bài cuối khóa, mình chuyển việc đó sang SQL. Phần hữu ích nhất là hàm cửa sổ: thay vì so với một "
                "ngưỡng cố định, mình so tồn hôm nay với trung bình 14 ngày của chính mã đó. Mã bán chậm không còn bị báo "
                "động giả, mã bán nhanh được nhìn thấy sớm hơn.\n\n"
                "Sau đó mình đặt lịch chạy trước 7 giờ. Giờ mình chỉ cần 5 phút để kiểm tra danh sách thay vì tự tay làm ra nó.\n\n"
                "Nếu bạn cũng đang lọc tay mỗi sáng, hãy thử bắt đầu từ một câu hỏi duy nhất mà bạn phải trả lời hằng ngày."
            ),
            "linkedin": (
                "Từ 45 phút lọc tay xuống 5 phút kiểm tra",
                "Từ 45 phút xuống 5 phút: đó là thời gian mình dành cho báo cáo tồn kho mỗi sáng, sau bài cuối khóa SQL.\n\n"
                "Điểm mấu chốt là so tồn hôm nay với trung bình 14 ngày của từng mã, không dùng một ngưỡng chung.\n\n"
                "Bạn đang đặt ngưỡng cảnh báo tồn kho như thế nào?"
            ),
            "facebook": (
                "Sáng nay mình không phải mở Excel",
                "Mỗi sáng mình mất 45 phút lọc hàng sắp hết. Giờ SQL làm sẵn trước 7 giờ, mình chỉ xem lại 5 phút.\n\n"
                "Hóa ra bài tập cuối khóa lại là thứ mình dùng mỗi ngày."
            ),
        },
        "saves": 12,
        "thanks": [("Mai", "Mình áp dụng cách so với trung bình 14 ngày, hết báo động giả luôn. Cảm ơn bạn!"),
                   ("Tuấn Anh", "Đúng thứ kho bên mình đang cần.")],
    },
    {
        "class": "SQL-K15", "student": "Lý Thanh Hà", "email": "ha.ly@example.test",
        "title": "Đối soát thanh toán", "stage": "published",
        "opening": "So hai file sao kê bằng VLOOKUP.\nLệch dòng nào thì dò mắt dòng đó.",
        "closing": (
            "Truy vấn đối chiếu giao dịch giữa cổng thanh toán và sổ bán hàng.\n"
            "Các giao dịch lệch được phân nhóm thành ba loại: thiếu, thừa và sai số tiền.\n"
            "Tỷ lệ khớp tự động đạt 98%, phần còn lại có danh sách để kiểm tra tay."
        ),
        "insight": {
            "progress_before": "Dò từng dòng lệch bằng VLOOKUP", "progress_after": "Đối chiếu tự động, chỉ xem phần lệch",
            "strengths": [
                {"text": "Chia giao dịch lệch thành ba loại nên biết ngay phải xử lý thế nào.",
                 "evidence": "Các giao dịch lệch được phân nhóm thành ba loại: thiếu, thừa và sai số tiền."},
                {"text": "Vẫn giữ danh sách kiểm tra tay cho phần không khớp.",
                 "evidence": "phần còn lại có danh sách để kiểm tra tay"},
            ],
            "impact": "98% giao dịch được khớp tự động, chỉ còn phần lệch cần người xem.",
            "impact_evidence": "Tỷ lệ khớp tự động đạt 98%",
        },
        "praise": "Hà chia ba loại lệch rất gọn. Kế toán đọc là biết phải làm gì tiếp theo.",
        "post": {
            "purpose": "career", "tone": "professional", "seconds": 141,
            "web": (
                "Đối soát thanh toán: chỉ xem phần lệch",
                "Trước khóa học, tôi đối soát bằng cách đặt hai file cạnh nhau và dò từng dòng. Cách đó chạy được khi dữ liệu "
                "còn ít, nhưng không thể tin cậy khi số giao dịch tăng lên.\n\n"
                "Ở bài cuối khóa, tôi viết truy vấn đối chiếu cổng thanh toán với sổ bán hàng, rồi chia phần lệch thành ba loại: "
                "thiếu, thừa và sai số tiền. Mỗi loại có một cách xử lý riêng, nên người nhận báo cáo biết việc tiếp theo.\n\n"
                "Kết quả là 98% giao dịch khớp tự động. Phần còn lại được đưa vào danh sách kiểm tra tay, không bị bỏ qua.\n\n"
                "Bài học của tôi: báo cáo tốt không dừng ở chỗ chỉ ra sai lệch, mà nói rõ sai kiểu gì."
            ),
            "linkedin": (
                "98% giao dịch khớp tự động",
                "98% giao dịch được khớp tự động, phần còn lại được chia thành ba loại lệch để xử lý.\n\n"
                "Đó là kết quả bài cuối khóa SQL của tôi về đối soát thanh toán. Tôi sẵn sàng trao đổi thêm về cách phân loại."
            ),
            "facebook": (
                "Hết cảnh dò mắt từng dòng",
                "Bài cuối khóa của tôi giúp việc đối soát chỉ còn xem phần lệch. 98% đã khớp tự động."
            ),
        },
        "saves": 7, "thanks": [("Phương", "Cách chia ba loại lệch dễ hiểu quá, cảm ơn bạn.")],
    },
    {
        "class": "MP-PBI-01", "student": "Đặng Thùy Dương", "email": "duong.dang@example.test",
        "title": "Báo cáo hiệu quả khuyến mãi Minh Phát", "stage": "waiting",
        "opening": "Tổng hợp doanh số khuyến mãi bằng Excel sau mỗi chương trình.\nChỉ biết bán được bao nhiêu, không biết có lãi hay không.",
        "closing": (
            "Báo cáo Power BI so sánh doanh số trước, trong và sau khuyến mãi của Công ty Minh Phát.\n"
            "Mô hình tách phần khách mua thêm khỏi phần khách mua sớm nên thấy đúng hiệu quả thật.\n"
            "Chương trình được xếp hạng theo lãi gộp, không theo doanh số.\n"
            "Bớt 6 giờ tổng hợp sau mỗi chương trình.\n"
            "Dự án Sao Mai đạt 3,5 tỷ đồng, người phụ trách là chị Nguyễn Thị Hạnh, hanh@minhphat.example."
        ),
    },
    {
        "class": "MP-PBI-01", "student": "Phan Tuấn Kiệt", "email": "kiet.phan@example.test",
        "title": "Theo dõi hao hụt hàng tươi", "stage": "waiting",
        "opening": "Ghi hao hụt vào sổ giấy ở từng cửa hàng.\nCuối tháng mới cộng lại.",
        "closing": (
            "Bảng theo dõi hao hụt hàng tươi theo ngày của 18 cửa hàng.\n"
            "Hao hụt được phân nhóm theo lý do: hết hạn, dập hỏng, sai đặt hàng.\n"
            "Cảnh báo tự động khi một cửa hàng vượt mức trung bình của cả chuỗi.\n"
            "Cửa hàng biết hao hụt ngay hôm sau thay vì chờ 30 ngày.\n"
            "Hoa Sen Mart là nơi thí điểm đầu tiên."
        ),
    },
    {
        "class": "AB-XLS-02", "student": "Võ Hải Đăng", "email": "dang.vo@example.test",
        "title": "Gộp báo cáo kho", "stage": "published",
        "opening": "Mỗi kho gửi một file Excel khác mẫu.\nPhải sửa tay tên cột trước khi gộp.",
        "closing": (
            "Quy trình Power Query gộp file của 6 kho về một mẫu chung.\n"
            "Tên cột được chuẩn hóa bằng bảng ánh xạ nên kho đổi mẫu cũng không hỏng.\n"
            "Gộp báo cáo tuần giảm từ 2 giờ còn 10 phút."
        ),
        "insight": {
            "progress_before": "Sửa tay tên cột của từng file", "progress_after": "Power Query tự gộp về một mẫu",
            "strengths": [
                {"text": "Dùng bảng ánh xạ tên cột nên kho đổi mẫu vẫn chạy.",
                 "evidence": "Tên cột được chuẩn hóa bằng bảng ánh xạ nên kho đổi mẫu cũng không hỏng."},
            ],
            "impact": "Gộp báo cáo tuần giảm từ 2 giờ còn 10 phút.",
            "impact_evidence": "Gộp báo cáo tuần giảm từ 2 giờ còn 10 phút.",
        },
        "praise": "Đăng nghĩ trước tới lúc mẫu file thay đổi, đó là thói quen của người làm dữ liệu tốt.",
        "post": {
            "purpose": "tips", "tone": "friendly", "seconds": 96,
            "internal": (
                "Gộp báo cáo 6 kho trong 10 phút",
                "Mỗi tuần mình nhận file từ 6 kho, mỗi nơi đặt tên cột một kiểu. Trước đây riêng việc sửa cho giống nhau đã mất "
                "phần lớn thời gian.\n\n"
                "Mình lập một bảng ánh xạ tên cột rồi để Power Query đọc theo bảng đó. Kho nào đổi mẫu, mình chỉ thêm một dòng "
                "vào bảng, không phải sửa quy trình.\n\n"
                "Từ 2 giờ, việc gộp giờ còn 10 phút. Nhóm nào đang nhận file từ nhiều nơi có thể dùng lại y nguyên cách này."
            ),
            "teams": ("Gộp file nhiều kho", "Mình có quy trình Power Query gộp file 6 kho trong 10 phút, ai cần thì nhắn mình."),
            "email": (
                "Đề xuất dùng chung quy trình gộp báo cáo kho",
                "Quy trình mới giúp gộp báo cáo tuần từ 2 giờ còn 10 phút. Mình đề xuất thử cho báo cáo công nợ trong tháng tới."
            ),
        },
        "saves": 5, "thanks": [("Nhóm Kế toán", "Tụi mình vừa áp dụng cho công nợ, chạy ngon!")],
    },
]
