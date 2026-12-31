import pytest

from app.services.masking import Masker, find_sensitive, normalize


def kinds(text, known=None):
    text = normalize(text)
    return [(span.kind, text[span.start:span.end]) for span in find_sensitive(text, known)]


@pytest.mark.parametrize("text, expected", [
    ("Liên hệ lan.nguyen@minhphat.com.vn nhé", [("contact", "lan.nguyen@minhphat.com.vn")]),
    ("Gọi 0912 345 678 hoặc +84 912.345.678", [("contact", "0912 345 678"), ("contact", "+84 912.345.678")]),
    ("Doanh thu 1,2 tỷ đồng, lãi 350 triệu.", [("money", "1,2 tỷ đồng"), ("money", "350 triệu")]),
    ("Giá 500.000đ, tức $20 hay 1.500 USD", [("money", "500.000đ"), ("money", "$20"), ("money", "1.500 USD")]),
    ("Số CCCD 001203004567", [("id", "001203004567")]),
    ("Tài khoản 19031234567890", [("id", "19031234567890")]),
    ("Dữ liệu của Công ty TNHH Bán lẻ Minh Phát năm nay", [("company", "Công ty TNHH Bán lẻ Minh Phát")]),
    ("Ngân sách của Công ty Mỹ phẩm Hoa Ban tăng", [("company", "Công ty Mỹ phẩm Hoa Ban")]),
    ("Công ty Cổ phần Đầu tư Xây dựng Hòa An", [("company", "Công ty Cổ phần Đầu tư Xây dựng Hòa An")]),
    ("công ty thời trang Lụa Việt có ba kho", [("company", "công ty thời trang Lụa Việt")]),
    ("Nhà máy Gạch men Thanh Hà đóng gói", [("company", "Nhà máy Gạch men Thanh Hà")]),
    ("Công ty Fahasa dùng Power BI", [("company", "Công ty Fahasa")]),
    ("Công ty Minh Phát chuyển sang Power BI", [("company", "Công ty Minh Phát")]),
    ("Cảm ơn chị Lan và anh Trần Quốc Bảo.", [("person", "Lan"), ("person", "Trần Quốc Bảo")]),
    ("Người lập: Đỗ Minh Khôi", [("person", "Đỗ Minh Khôi")]),
])
def test_sensitive_data_is_found(text, expected):
    assert kinds(text) == expected


@pytest.mark.parametrize("text", [
    "Bảng gồm 2 triệu dòng và 500 nghìn giao dịch",
    "Giảm 40% thời gian, bớt 3 giờ mỗi tuần, năm 2026",
    "Cửa hàng tại Thành phố Hồ Chí Minh và Hà Nội",
    "Công ty tôi cần báo cáo tuần; giá trị lan tỏa rộng",
    "Công ty thực phẩm nơi tôi làm dùng Excel và Power BI",
    "Tỷ lệ hoàn thành đạt 95,5% trên 12 chi nhánh",
])
def test_ordinary_analysis_text_is_kept(text):
    assert kinds(text) == []


def test_known_terms_match_any_case_and_decomposed_unicode():
    import unicodedata
    text = unicodedata.normalize("NFD", "Dự án SAO MAI của MINH PHÁT")
    masker = Masker({"company": ["Minh Phát"], "term": ["Sao Mai"]})
    assert masker.mask(text) == normalize("Dự án [thông tin riêng 1] của [công ty 1]")


def test_single_word_name_does_not_hide_ordinary_words():
    assert kinds("Lan chia sẻ để lan tỏa", {"person": ["Lan"]}) == [("person", "Lan")]


def test_same_original_keeps_one_placeholder_across_texts():
    masker = Masker({"company": ["Minh Phát"]})
    assert masker.mask("Minh Phát tăng 1 tỷ đồng") == "[công ty 1] tăng [số tiền 1]"
    assert masker.mask("minh phát lãi 1 tỷ đồng, lỗ 2 tỷ đồng") == "[công ty 1] lãi [số tiền 1], lỗ [số tiền 2]"
    assert [item.original for item in masker.items] == ["Minh Phát", "1 tỷ đồng", "2 tỷ đồng"]


def test_overlapping_matches_leave_nothing_behind():
    masked = Masker({"term": ["Minh Phát Mart"]}).mask("Công ty Minh Phát Mart Hà Đông báo lãi")
    assert "Minh" not in masked and "Mart" not in masked and "Đông" not in masked
