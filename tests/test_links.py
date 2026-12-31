"""Máy chủ mở link do người dùng đưa, nên phải chắc rằng nó chỉ đi tới Google."""

import io
from email.message import Message
from urllib.request import Request

import pytest

from app.core.errors import StudyCareError
from app.services import links

ID = "1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789"


@pytest.mark.parametrize("url, expected", [
    (f"https://docs.google.com/document/d/{ID}/edit?tab=t.0", f"https://docs.google.com/document/d/{ID}/export?format=txt"),
    (f"https://docs.google.com/presentation/u/0/d/{ID}/edit", f"https://docs.google.com/presentation/d/{ID}/export/pptx"),
    (f"https://docs.google.com/spreadsheets/d/{ID}", f"https://docs.google.com/spreadsheets/d/{ID}/export?format=xlsx"),
    (f"https://drive.google.com/file/d/{ID}/view?usp=sharing", f"https://drive.google.com/uc?export=download&id={ID}"),
    (f"https://drive.google.com/open?id={ID}", f"https://drive.google.com/uc?export=download&id={ID}"),
])
def test_share_links_become_download_addresses(url, expected):
    assert links.download_target(url)[0] == expected


@pytest.mark.parametrize("url", [
    f"http://docs.google.com/document/d/{ID}", "https://localhost/admin", "http://169.254.169.254/latest/meta-data",
    f"https://docs.google.com.evil.test/document/d/{ID}", f"https://evil.test@127.0.0.1/document/d/{ID}",
    "https://docs.google.com/document/d/../../etc", "file:///etc/passwd", "không phải link",
])
def test_other_addresses_are_refused(url):
    with pytest.raises(StudyCareError):
        links.download_target(url)


@pytest.mark.parametrize("target, allowed", [
    ("https://doc-0s-text.googleusercontent.com/export/abc", True),
    ("https://drive.usercontent.google.com/download?id=1", True),
    ("https://accounts.google.com/ServiceLogin", False), ("http://127.0.0.1:8000/", False),
    ("https://googleusercontent.com.evil.test/", False), ("http://doc.googleusercontent.com/", False),
])
def test_redirects_stay_on_google(target, allowed):
    def follow():
        return links._GoogleOnly().redirect_request(
            Request("https://docs.google.com/x"), io.BytesIO(), 302, "Found", Message(), target)

    if allowed:
        assert follow().full_url == target
    else:
        with pytest.raises(StudyCareError):
            follow()


def test_student_hands_in_a_google_doc(world, monkeypatch):
    class Response(io.BytesIO):
        headers = Message()

    opened = []

    class Opener:
        def open(self, address, timeout):
            opened.append(address)
            return Response("Báo cáo Power BI năm trang.\nTự động gộp dữ liệu nên bớt 3 giờ mỗi tuần.".encode("utf-8-sig"))

    monkeypatch.setattr(links, "build_opener", lambda *_: Opener())
    project_id = world.submit_work(closing="")
    link = world.send_link(project_id)
    form = {"title": "Bài của em", "closing_url": f"https://docs.google.com/document/d/{ID}/edit"}
    # Không có link hợp lệ của học viên thì máy chủ không mở địa chỉ nào.
    world.fails("unauthorized", "post", f"/share/projects/{project_id}/work", data=form)
    assert opened == []
    world.ok("post", f"/share/projects/{project_id}/work", link=link, data=form)
    project = world.project(world.ok("get", "/share", link=link), project_id)
    assert "3 giờ" in project["insight"]["impact"] and len(opened) == 1
