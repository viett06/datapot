from app.services.verification import check_post, is_quoted, unknown_numbers


def check(text, **overrides):
    options = {"sources": ["Bớt 3 giờ mỗi tuần, 5 trang"], "known": {}, "allowed": [], "confirmed": [],
               "can_reveal": True} | overrides
    return [(finding.kind, finding.text) for finding in check_post(text, **options)]


def test_numbers_must_come_from_the_sources():
    source = "Giảm 1.200 dòng lỗi, đạt 95,5%, trong ba tháng"
    assert unknown_numbers("1200 dòng, 95.5 %, 3 tháng", [source]) == []
    assert unknown_numbers("Giảm 40% và 95,5", [source]) == ["40%", "95,5"]


def test_list_markers_and_placeholders_are_not_data():
    assert unknown_numbers("1. Làm sạch\n2) Vẽ biểu đồ\n[số tiền 7]", ["không có số"]) == []
    # Số trong ký hiệu che không được dùng làm bằng chứng.
    assert unknown_numbers("Có 7 trang", ["Lãi [số tiền 7]"]) == ["7"]


def test_evidence_must_be_verbatim():
    source = "Báo cáo tách giá vốn\n theo từng nhóm hàng."
    assert is_quoted("“tách giá vốn theo từng nhóm hàng”", source)
    assert not is_quoted("tách lợi nhuận theo nhóm hàng", source)
    assert not is_quoted("báo", source)


def test_leaks_and_invented_numbers_are_reported():
    assert check("Bớt 3 giờ mỗi tuần cho anh Tuấn, tiết kiệm 80%") == [("person", "Tuấn"), ("number", "80%")]
    assert check("Nhờ [công ty 1] hỗ trợ") == [("placeholder", "[công ty 1]")]


def test_names_shown_by_consent_are_not_leaks():
    assert check("Cảm ơn thầy Hoàng Nam", allowed=["Hoàng Nam"]) == []
    # Học viên tên Phát không làm lọt tên công ty Minh Phát.
    known = {"company": ["Minh Phát"]}
    assert check("Dữ liệu Minh Phát", allowed=["Phát"], known=known) == [("company", "Minh Phát")]


def test_company_data_cannot_be_confirmed_by_the_student():
    text = "Doanh thu 2 tỷ đồng, tăng 12%"
    confirmed = ["2 tỷ đồng", "12%"]
    assert check(text, confirmed=confirmed) == []
    assert check(text, confirmed=confirmed, can_reveal=False) == [("money", "2 tỷ đồng")]
