"""Một Datapot thu nhỏ cho test: nhân sự, công ty, lớp và các thao tác qua HTTP thật."""

from datetime import date

from app.models import Company, CourseClass, StaffMember
from app.services.access import hash_code

OPENING = "Bảng Excel nhập tay doanh thu từng ngày.\nMỗi tuần tổng hợp mất 4 giờ và hay sai số."
CLOSING = (
    "Báo cáo Power BI năm trang về doanh thu và lãi gộp.\n"
    "Mô hình tách giá vốn theo từng nhóm hàng nên thấy ngay nhóm nào lãi thật.\n"
    "Dữ liệu được tự động làm sạch bằng Power Query trước khi vào mô hình.\n"
    "Báo cáo giúp bớt 3 giờ tổng hợp mỗi tuần.\n"
    "Doanh thu quý của Công ty Minh Phát là 12 tỷ đồng, liên hệ chị Hạnh 0912 345 678."
)


class World:
    def __init__(self, client, session_factory):
        self.client, self.sessions = client, session_factory
        with session_factory.begin() as db:
            company = Company(code="MP", name="Minh Phát", sensitive_terms=["Sao Mai"], reader_token="reader-mp")
            other = Company(code="AB", name="An Bình", reader_token="reader-ab")
            db.add_all([company, other])
            db.flush()
            staff = {
                "assistant": StaffMember(name="Phạm Thu Trang", role="assistant", code_hash=hash_code("assistant")),
                "lecturer": StaffMember(name="Vũ Hoàng Nam", role="lecturer", code_hash=hash_code("lecturer")),
                "marketing": StaffMember(name="Đỗ Hà My", role="marketing", code_hash=hash_code("marketing")),
                "company": StaffMember(name="Lê Bích Ngọc", role="company", company_id=company.id,
                                       code_hash=hash_code("company")),
                "other_company": StaffMember(name="Trần Văn Bình", role="company", company_id=other.id,
                                             code_hash=hash_code("other_company")),
            }
            db.add_all(staff.values())
            db.flush()
            self.classes = {}
            for key, owner in (("open", None), ("enterprise", company.id)):
                record = CourseClass(
                    code=key.upper(), course_name="Power BI thực chiến", ends_on=date(2026, 12, 30), company_id=owner,
                    lecturer_id=staff["lecturer"].id, assistant_id=staff["assistant"].id)
                db.add(record)
                db.flush()
                self.classes[key] = record.id
        self.tokens = {role: self.ok("post", "/session", json={"code": role})["token"] for role in staff}

    def call(self, method, path, *, role=None, link=None, reader=None, **kwargs):
        headers = {}
        if role:
            headers["Authorization"] = f"Bearer {self.tokens[role]}"
        if link:
            headers["X-Share-Token"] = link
        if reader:
            headers["X-Reader-Token"] = reader
        return self.client.request(method, f"/api/v1{path}", headers=headers, **kwargs)

    def ok(self, method, path, **kwargs):
        response = self.call(method, path, **kwargs)
        assert response.status_code < 300, response.text
        return response.json() if response.content else None

    def fails(self, code, method, path, **kwargs):
        response = self.call(method, path, **kwargs)
        assert response.status_code >= 400 and response.json()["code"] == code, response.text
        return response.json()

    # --- các bước của luồng ---

    def submit_work(self, kind="open", name="Nguyễn Ngọc Lan", email="lan@example.test", closing=CLOSING):
        """Trợ giảng thêm học viên cùng bài đã nộp; closing rỗng nghĩa là học viên sẽ tự nộp."""
        return self.ok("post", f"/classes/{self.classes[kind]}/projects", role="assistant", data={
            "full_name": name, "email": email, "title": "Báo cáo doanh thu" if closing else "", "opening_text": OPENING,
            "closing_text": closing})["id"]

    def praise(self, project_id, text="Em tách giá vốn rất rõ, nhìn là biết nhóm nào lãi."):
        return self.ok("put", f"/projects/{project_id}/praise", role="lecturer", json={"text": text})

    def send_link(self, project_id):
        return self.ok("post", f"/projects/{project_id}/link", role="assistant")["token"]

    def analyze(self, link, project_id):
        """Trang học viên gọi khi mở bài; TestClient chạy xong việc nền rồi mới trả lời."""
        self.ok("post", f"/share/projects/{project_id}/analyze", link=link)
        return self.project(self.ok("get", "/share", link=link), project_id)

    def choose_level(self, level):
        return self.ok("put", f"/company/classes/{self.classes['enterprise']}/share-level", role="company",
                       json={"level": level})

    def project(self, page, project_id):
        return next(item for item in page["projects"] if item["id"] == project_id)

    def draft(self, link, project_id, **wish):
        command = {"purpose": "tips", "tone": "friendly", "wish": ""} | wish
        page = self.ok("post", f"/share/projects/{project_id}/post", link=link, json=command)
        return self.project(page, project_id)["post"]

    def submit(self, link, post, *, consent=True, confirmed=()):
        return self.call("post", f"/share/posts/{post['id']}/submit", link=link, json={
            "consent": consent, "confirmed_terms": list(confirmed), "active_seconds": 110})

    def ready_post(self, kind="open", **student):
        """Đưa một học viên tới lúc có bài nháp sạch, sẵn sàng bấm đăng."""
        project_id = self.submit_work(kind, **student)
        link = self.send_link(project_id)
        self.analyze(link, project_id)
        self.praise(project_id)
        self.ok("put", f"/share/projects/{project_id}/impact", link=link, json={"status": "confirmed"})
        return project_id, link, self.draft(link, project_id)
