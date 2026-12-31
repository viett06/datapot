"""Chốt an toàn: chưa đủ đồng ý hoặc còn lộ dữ liệu thì không đường nào đăng được."""

import pytest


def edit(world, link, post, body, channel="web", confirmed=()):
    return world.ok("put", f"/share/posts/{post['id']}/versions/{channel}", link=link, json={
        "title": "Tiêu đề mới", "body": body, "confirmed_terms": list(confirmed)})


def test_enterprise_class_is_closed_until_the_company_chooses(world):
    project_id = world.submit_work("enterprise")
    link = world.send_link(project_id)
    world.analyze(link, project_id)
    command = {"purpose": "tips", "tone": "friendly"}
    world.fails("sharing_blocked", "post", f"/share/projects/{project_id}/post", link=link, json=command)
    world.choose_level("blocked")
    world.fails("sharing_blocked", "post", f"/share/projects/{project_id}/post", link=link, json=command)
    # Vẫn xem được giá trị của bài và nhận lời khen.
    world.praise(project_id)
    assert world.project(world.ok("get", "/share", link=link), project_id)["praise"]


def test_consent_is_required(world):
    _, link, post = world.ready_post()
    assert world.submit(link, post, consent=False).json()["code"] == "consent_required"


def test_leaks_typed_by_the_student_are_stopped_on_the_server(world):
    world.choose_level("public")
    _, link, post = world.ready_post("enterprise")
    for body, kind in (
        ("Mình làm báo cáo cho minh phát mỗi tuần.", "company"), ("Dự án Sao Mai rất thú vị với mình.", "term"),
        ("Gọi mình qua số 0987 654 321 nhé.", "contact"), ("Doanh thu đạt 12 tỷ đồng trong quý.", "money"),
    ):
        edit(world, link, post, body)
        response = world.submit(link, post, confirmed=["minh phát", "Sao Mai", "12 tỷ đồng", "0987 654 321"]).json()
        assert response["code"] == "unsafe_content"
        assert [(item["kind"], item["can_confirm"]) for item in response["findings"]] == [(kind, False)]


def test_unknown_numbers_need_confirmation(world):
    _, link, post = world.ready_post()
    edit(world, link, post, "Báo cáo giúp nhanh hơn 80% so với trước.")
    assert world.submit(link, post).json()["findings"][0]["text"] == "80%"
    assert world.submit(link, post, confirmed=["80%"]).status_code == 200


def test_internal_level_never_reaches_the_public_web(world):
    world.choose_level("internal")
    _, link, post = world.ready_post("enterprise")
    assert [version["channel"] for version in post["versions"]] == ["internal", "teams", "email"]
    world.submit(link, post)
    assert world.ok("get", "/stories")["stories"] == []
    assert world.ok("get", "/reviews", role="marketing") == {"waiting": [], "published": []}
    story = world.ok("get", "/stories", reader="reader-mp")["stories"][0]
    world.fails("not_found", "get", f"/stories/{story['slug']}")
    world.fails("not_found", "get", f"/stories/{story['slug']}", reader="reader-ab")
    world.fails("unauthorized", "get", "/stories", reader="wrong")


def test_company_reviews_before_marketing(world):
    world.choose_level("public_review")
    project_id, link, post = world.ready_post("enterprise")
    world.submit(link, post)
    assert not world.project(world.ok("get", "/share", link=link), project_id)["post"]["can_copy"]
    path, approve = f"/reviews/{post['id']}", {"decision": "approved"}
    world.fails("conflict", "post", path, role="marketing", json=approve)
    world.fails("not_found", "post", path, role="other_company", json=approve)
    world.ok("post", path, role="company", json=approve)
    assert world.project(world.ok("get", "/share", link=link), project_id)["post"]["can_copy"]
    world.ok("post", path, role="marketing", json=approve)
    assert len(world.ok("get", "/stories")["stories"]) == 1


def test_lowering_the_level_takes_posts_down(world):
    world.choose_level("public")
    _, link, post = world.ready_post("enterprise")
    world.submit(link, post)
    world.ok("post", f"/reviews/{post['id']}", role="marketing", json={"decision": "approved"})
    assert world.choose_level("internal") == {"withdrawn": 1}
    assert world.ok("get", "/stories")["stories"] == []
    assert world.submit(link, post).json()["code"] == "conflict"


def test_new_sensitive_terms_block_a_waiting_post(world):
    world.choose_level("public")
    _, link, post = world.ready_post("enterprise")
    world.submit(link, post)
    world.ok("put", "/company/sensitive-terms", role="company", json={"terms": ["giá vốn"]})
    response = world.fails("unsafe_content", "post", f"/reviews/{post['id']}", role="marketing",
                           json={"decision": "approved"})
    assert "giá vốn" in {item["text"].casefold() for item in response["findings"]}


def test_public_statements_are_checked_too(world):
    project_id = world.submit_work("enterprise")
    world.fails("unsafe_content", "put", f"/projects/{project_id}/praise", role="lecturer",
                json={"text": "Báo cáo cho Minh Phát rất rõ ràng."})
    link = world.send_link(project_id)
    world.analyze(link, project_id)
    world.fails("unsafe_content", "put", f"/share/projects/{project_id}/impact", link=link,
                json={"status": "confirmed", "text": "Tiết kiệm 20 triệu đồng mỗi tháng."})


@pytest.mark.parametrize("method, path, role", [
    ("get", "/classes", "marketing"), ("get", "/reviews", "assistant"), ("get", "/company", "marketing"),
    ("get", "/metrics", "company"), ("get", "/classes/options", "lecturer"),
])
def test_roles_are_separated(world, method, path, role):
    world.fails("forbidden", method, path, role=role)


def test_access_needs_a_valid_credential(world):
    world.fails("unauthorized", "get", "/classes")
    world.fails("unauthorized", "get", "/share", link="not-a-real-token")
    world.fails("unauthorized", "post", "/session", json={"code": "wrong"})
    assert world.ok("get", "/session/demo") == []
    world.fails("not_found", "post", "/session/demo", json={"staff_id": 1})


def test_a_link_only_opens_its_own_student(world):
    _, link, post = world.ready_post()
    other = world.submit_work(name="Trần Minh Khôi", email="khoi@example.test")
    other_link = world.send_link(other)
    world.fails("not_found", "post", f"/share/posts/{post['id']}/withdraw", link=other_link)
    world.fails("not_found", "put", f"/share/projects/{other}/value", link=link, json={"feels_valuable": True})
    # Giảng viên không thấy link của học viên.
    detail = world.ok("get", f"/classes/{world.classes['open']}", role="lecturer")
    assert all(project["link"] is None for project in detail["projects"])
