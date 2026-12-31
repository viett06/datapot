"""allow projects without work

Học viên được thêm vào lớp trước, rồi tự nộp bài khi mở link.

Revision ID: 0002
Revises: 0001
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

NAME = op.f("ck_projects_valid_status")


def upgrade() -> None:
    op.drop_constraint(NAME, "projects", type_="check")
    op.create_check_constraint(NAME, "projects", "status IN ('empty', 'waiting', 'analyzing', 'ready', 'failed')")


def downgrade() -> None:
    # Bản cũ không có trạng thái "chưa nộp"; giữ lại học viên thay vì xóa.
    op.execute("UPDATE projects SET status = 'waiting' WHERE status = 'empty'")
    op.drop_constraint(NAME, "projects", type_="check")
    op.create_check_constraint(NAME, "projects", "status IN ('waiting', 'analyzing', 'ready', 'failed')")
