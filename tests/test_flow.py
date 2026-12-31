"""Luồng 7 bước của đề xuất, đi qua HTTP từ đầu tới cuối."""

from sqlalchemy import select

from app.core.config import settings
from app.models import Post
from app.services.ai.offline import OfflineWriter
from tests.world import CLOSING

VISITOR = "7c1f3f3e-52a1-4c55-9a7e-0f6f0a3b2a11"


def test_public_class_from_submission_to_thanks(world):
    # 1–2. Bài đã nộp có sẵn khi học viên mở link; chưa ai gọi AI.
    project_id = world.submit_work()
    link = world.send_link(project_id)
    page = world.ok("get", "/share", link=link)
    project = world.project(page, page["current_project_id"])
    assert page["student_name"] == "Nguyễn Ngọc Lan"
    assert (project["status"], project["insight"], project["can_submit"]) == ("waiting", None, True)

    # 3. AI tìm giá trị khi học viên vào xem.
    project = world.analyze(link, project_id)
    assert project["status"] == "ready" and project["insight"]["impact_status"] == "suggested"
    assert "3 giờ" in project["insight"]["impact"] and len(project["insight"]["strengths"]) >= 2

    # 4. Giảng viên thấy phân tích, ký một câu; học viên nhận được ngay.
    detail = world.ok("get", f"/classes/{world.classes['open']}", role="lecturer")
    assert detail["projects"][0]["insight"]["impact"] == project["insight"]["impact"]
    world.praise(project_id)
    project = world.project(world.ok("get", "/share", link=link), project_id)
    assert project["praise"]["lecturer"] == "Vũ Hoàng Nam" and not project["can_submit"]
    world.ok("put", f"/share/projects/{project_id}/value", link=link, json={"feels_valuable": True})
    world.ok("put", f"/share/projects/{project_id}/impact", link=link, json={"status": "confirmed"})

    # 5. AI viết ba bản, dữ liệu công ty không lọt vào bản nào.
    post = world.draft(link, project_id)
    assert [version["channel"] for version in post["versions"]] == ["web", "linkedin", "facebook"]
    masked = [item["original"] for item in project["masked"]]
    everything = " ".join(version["title"] + version["body"] for version in post["versions"])
    for secret in ("Minh Phát", "12 tỷ", "Hạnh", "0912"):
        assert secret not in everything
        assert any(secret in original for original in masked)
    assert all(version["findings"] == [] for version in post["versions"]) and not post["can_copy"]

    # 6. Học viên bấm đăng, Marketing duyệt.
    assert world.submit(link, post).status_code == 200
    assert world.ok("get", "/stories")["stories"] == []
    item = world.ok("get", "/reviews", role="marketing")["waiting"][0]
    assert item["student_name"] == "Nguyễn Ngọc Lan" and item["findings"] == []
    world.ok("post", f"/reviews/{item['id']}", role="marketing", json={"decision": "approved"})
    story = world.ok("get", "/stories")["stories"][0]
    assert world.ok("get", f"/stories/{story['slug']}")["praise"]["text"].startswith("Em tách giá vốn")

    # 7. Lượt lưu và lời cảm ơn về lại với học viên.
    for _ in range(2):
        assert world.ok("put", f"/stories/{story['slug']}/save", json={"visitor_id": VISITOR}) == {"saves": 1}
    world.ok("post", f"/stories/{story['slug']}/thanks",
             json={"visitor_id": VISITOR, "sender_name": "Tuấn", "message": "Mình áp dụng được ngay."})
    project = world.project(world.ok("get", "/share", link=link), project_id)
    assert project["post"]["saves"] == 1 and project["new_reactions"] == 2
    assert project["thanks"][0]["message"] == "Mình áp dụng được ngay."
    world.ok("post", "/share/seen", link=link)
    assert world.project(world.ok("get", "/share", link=link), project_id)["new_reactions"] == 0

    metrics = {item["key"]: item["value"] for item in world.ok("get", "/metrics", role="marketing")["metrics"]}
    assert metrics == {"feels_valuable": 100, "students_sharing": 100, "self_posted": 0, "minutes_spent": 1.8,
                       "data_leaks": 0}


def test_returning_student_posts_another_project_without_an_invitation(world):
    first, link, post = world.ready_post()
    world.submit(link, post)
    second = world.submit_work("enterprise")  # cùng email, khóa khác, chưa được gửi link
    world.choose_level("public")
    page = world.ok("get", "/share", link=link)
    assert {item["id"] for item in page["projects"]} == {first, second}
    world.analyze(link, second)
    world.submit(link, world.draft(link, second))
    for item in world.ok("get", "/reviews", role="marketing")["waiting"]:
        world.ok("post", f"/reviews/{item['id']}", role="marketing", json={"decision": "approved"})
    metrics = {item["key"]: item["value"] for item in world.ok("get", "/metrics", role="marketing")["metrics"]}
    assert metrics["self_posted"] == 50
    slug = page["student_slug"]
    assert len(world.ok("get", f"/profiles/{slug}")["stories"]) == 2


def test_marketing_can_ask_for_changes_and_take_a_post_down(world):
    project_id, link, post = world.ready_post()
    world.submit(link, post)
    path = f"/reviews/{post['id']}"
    world.fails("invalid_request", "post", path, role="marketing", json={"decision": "changes_requested"})
    world.ok("post", path, role="marketing",
             json={"decision": "changes_requested", "reason": "quality", "note": "Thêm một ví dụ cụ thể."})
    current = world.project(world.ok("get", "/share", link=link), project_id)["post"]
    assert current["can_edit"] and current["review_note"] == "Thêm một ví dụ cụ thể."

    world.submit(link, post)
    world.ok("post", path, role="marketing", json={"decision": "approved"})
    world.fails("conflict", "post", path, role="marketing", json={"decision": "approved"})
    world.ok("post", path, role="marketing",
             json={"decision": "taken_down", "reason": "data_leak", "note": "Còn lộ tên dự án."})
    assert world.ok("get", "/stories")["stories"] == []
    metrics = {item["key"]: item["value"] for item in world.ok("get", "/metrics", role="marketing")["metrics"]}
    assert metrics["data_leaks"] == 1


def test_student_can_withdraw_and_repost(world):
    _, link, post = world.ready_post()
    world.submit(link, post)
    world.ok("post", f"/reviews/{post['id']}", role="marketing", json={"decision": "approved"})
    world.ok("post", f"/share/posts/{post['id']}/withdraw", link=link)
    assert world.ok("get", "/stories")["stories"] == []
    assert world.submit(link, post).status_code == 200


def test_shorten_gives_ai_a_word_limit_and_masked_text(world, monkeypatch):
    """Hướng dẫn "200–320 từ" của bản web từng khiến lệnh rút gọn không có tác dụng."""
    _, link, post = world.ready_post()
    sent = []

    def record(self, instruction, data, schema):
        sent.append(data)
        return schema(title="Ngắn", body="Báo cáo bớt 3 giờ mỗi tuần.")

    monkeypatch.setattr(OfflineWriter, "generate", record)
    url = f"/share/posts/{post['id']}/versions/web"
    body = " ".join(["từ"] * 99) + " 0912345678"
    world.ok("put", url, link=link, json={"title": "Bài", "body": body, "confirmed_terms": []})
    world.ok("post", f"{url}/rewrite", link=link, json={"action": "shorter"})
    world.ok("post", f"{url}/rewrite", link=link, json={"action": "warmer"})
    assert sent[0]["max_words"] == 60 and "max_words" not in sent[1]
    assert "0912345678" not in sent[0]["body"]


def test_tapping_a_paragraph_changes_only_that_paragraph(world, monkeypatch):
    _, link, post = world.ready_post()
    url = f"/share/posts/{post['id']}/versions/web"
    world.ok("put", url, link=link, json={
        "title": "Giữ tiêu đề", "body": "Đoạn một.\n\nGọi 0912345678 nhé.\n\nĐoạn ba.", "confirmed_terms": []})
    sent = []

    def record(self, instruction, data, schema):
        sent.append(data)
        return schema(title="Bị bỏ qua", body="Đoạn hai\n\nđã chỉnh.")

    monkeypatch.setattr(OfflineWriter, "generate", record)
    page = world.ok("post", f"{url}/rewrite", link=link, json={"action": "reword", "paragraph": 1})
    version = page["projects"][0]["post"]["versions"][0]
    assert (version["title"], version["body"]) == ("Giữ tiêu đề", "Đoạn một.\n\nĐoạn hai\nđã chỉnh.\n\nĐoạn ba.")
    assert "0912345678" not in sent[0]["body"] + sent[0]["whole_post"]
    world.fails("invalid_request", "post", f"{url}/rewrite", link=link, json={"action": "reword", "paragraph": 3})
    assert len(sent) == 1


def test_student_hands_in_work_and_can_replace_it_until_someone_relies_on_it(world):
    project_id = world.submit_work(closing="")
    link, path = world.send_link(project_id), f"/share/projects/{project_id}/work"
    project = world.project(world.ok("get", "/share", link=link), project_id)
    assert (project["status"], project["has_opening"]) == ("empty", True)
    world.analyze(link, project_id)  # chưa có bài thì không có gì để phân tích
    world.fails("invalid_file", "post", path, link=link, data={"title": "Bài của em"})

    world.ok("post", path, link=link, data={"title": "Bài của em", "closing_text": CLOSING})
    project = world.project(world.ok("get", "/share", link=link), project_id)
    assert (project["title"], project["status"]) == ("Bài của em", "ready") and project["insight"]["progress_before"]
    world.ok("put", f"/share/projects/{project_id}/value", link=link, json={"feels_valuable": True})
    world.ok("post", path, link=link, data={"title": "Bản mới", "closing_text": CLOSING.replace("3 giờ", "5 giờ")})
    project = world.project(world.ok("get", "/share", link=link), project_id)
    assert "5 giờ" in project["insight"]["impact"] and project["insight"]["feels_valuable"] is None

    world.praise(project_id)
    world.fails("conflict", "post", path, link=link, data={"title": "Bản nữa", "closing_text": CLOSING})
    other = world.send_link(world.submit_work(name="Trần Minh Khôi", email="khoi@example.test"))
    world.fails("not_found", "post", path, link=other, data={"title": "Bài lạ", "closing_text": CLOSING})


def test_each_work_is_analyzed_once_even_when_several_people_ask(world, monkeypatch):
    calls = []
    original = OfflineWriter.generate
    monkeypatch.setattr(OfflineWriter, "generate", lambda self, *args: calls.append(1) or original(self, *args))
    project_id = world.submit_work()
    link = world.send_link(project_id)
    world.analyze(link, project_id)
    world.analyze(link, project_id)
    assert world.ok("post", f"/classes/{world.classes['open']}/analyze", role="assistant") == {"started": 0}
    assert len(calls) == 1


def test_student_can_log_in_with_the_code_from_the_invitation(world):
    project_id = world.submit_work()
    invite = world.ok("post", f"/projects/{project_id}/link", role="assistant")
    session = world.ok("post", "/session/student", json={
        "email": "LAN@example.test", "code": invite["code"].lower().replace("-", " ")})
    assert session == {"token": invite["token"], "name": "Nguyễn Ngọc Lan"}
    for email, code in (("lan@example.test", "AAAA-AAAA"), ("la@example.test", invite["code"])):
        world.fails("unauthorized", "post", "/session/student", json={"email": email, "code": code})


def test_demo_student_entry_needs_demo_mode(world, monkeypatch):
    project_id = world.submit_work()
    assert world.ok("get", "/share/demo") == []
    world.fails("not_found", "post", "/share/demo", json={"project_id": project_id})

    monkeypatch.setattr(settings, "DEMO_MODE", True)
    assert world.ok("get", "/share/demo") == [
        {"project_id": project_id, "student_name": "Nguyễn Ngọc Lan", "stage": "waiting"}]
    token = world.ok("post", "/share/demo", json={"project_id": project_id})["token"]
    world.analyze(token, project_id)
    # Tự vào đăng, không phải do trợ giảng nhắc.
    world.draft(token, project_id)
    with world.sessions() as db:
        assert db.scalar(select(Post.origin)) == "self"
