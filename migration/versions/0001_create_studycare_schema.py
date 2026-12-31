"""create studycare schema

Revision ID: 0001
Revises: 
Create Date: 2026-12-31 17:04:39.590575

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('companies',
    sa.Column('code', sa.String(length=40), nullable=False),
    sa.Column('name', sa.String(length=160), nullable=False),
    sa.Column('sensitive_terms', sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), 'postgresql'), server_default='[]', nullable=False),
    sa.Column('reader_token', sa.String(length=64), nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_companies')),
    sa.UniqueConstraint('code', name=op.f('uq_companies_code')),
    sa.UniqueConstraint('reader_token', name=op.f('uq_companies_reader_token'))
    )
    op.create_table('students',
    sa.Column('email', sa.String(length=254), nullable=False),
    sa.Column('full_name', sa.String(length=160), nullable=False),
    sa.Column('slug', sa.String(length=80), nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_students')),
    sa.UniqueConstraint('email', name=op.f('uq_students_email')),
    sa.UniqueConstraint('slug', name=op.f('uq_students_slug'))
    )
    op.create_table('staff_members',
    sa.Column('company_id', sa.Integer(), nullable=True),
    sa.Column('name', sa.String(length=160), nullable=False),
    sa.Column('role', sa.String(length=16), nullable=False),
    sa.Column('code_hash', sa.String(length=64), nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("(role = 'company') = (company_id IS NOT NULL)", name=op.f('ck_staff_members_company_role')),
    sa.CheckConstraint("role IN ('assistant', 'lecturer', 'marketing', 'company')", name=op.f('ck_staff_members_valid_role')),
    sa.ForeignKeyConstraint(['company_id'], ['companies.id'], name=op.f('fk_staff_members_company_id_companies')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_staff_members')),
    sa.UniqueConstraint('code_hash', name=op.f('uq_staff_members_code_hash'))
    )
    op.create_index(op.f('ix_staff_members_company_id'), 'staff_members', ['company_id'], unique=False)
    op.create_table('classes',
    sa.Column('company_id', sa.Integer(), nullable=True),
    sa.Column('lecturer_id', sa.Integer(), nullable=False),
    sa.Column('assistant_id', sa.Integer(), nullable=False),
    sa.Column('code', sa.String(length=40), nullable=False),
    sa.Column('course_name', sa.String(length=160), nullable=False),
    sa.Column('ends_on', sa.Date(), nullable=False),
    sa.Column('share_level', sa.String(length=16), nullable=True),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("share_level IN ('blocked', 'internal', 'public_review', 'public')", name=op.f('ck_classes_valid_share_level')),
    sa.CheckConstraint('company_id IS NOT NULL OR share_level IS NULL', name=op.f('ck_classes_share_level_scope')),
    sa.ForeignKeyConstraint(['assistant_id'], ['staff_members.id'], name=op.f('fk_classes_assistant_id_staff_members')),
    sa.ForeignKeyConstraint(['company_id'], ['companies.id'], name=op.f('fk_classes_company_id_companies')),
    sa.ForeignKeyConstraint(['lecturer_id'], ['staff_members.id'], name=op.f('fk_classes_lecturer_id_staff_members')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_classes')),
    sa.UniqueConstraint('code', name=op.f('uq_classes_code'))
    )
    op.create_index(op.f('ix_classes_assistant_id'), 'classes', ['assistant_id'], unique=False)
    op.create_index(op.f('ix_classes_company_id'), 'classes', ['company_id'], unique=False)
    op.create_index(op.f('ix_classes_lecturer_id'), 'classes', ['lecturer_id'], unique=False)
    op.create_table('projects',
    sa.Column('class_id', sa.Integer(), nullable=False),
    sa.Column('student_id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=200), nullable=False),
    sa.Column('opening_text', sa.Text(), nullable=False),
    sa.Column('closing_text', sa.Text(), nullable=False),
    sa.Column('status', sa.String(length=16), server_default='waiting', nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("status IN ('waiting', 'analyzing', 'ready', 'failed')", name=op.f('ck_projects_valid_status')),
    sa.ForeignKeyConstraint(['class_id'], ['classes.id'], name=op.f('fk_projects_class_id_classes')),
    sa.ForeignKeyConstraint(['student_id'], ['students.id'], name=op.f('fk_projects_student_id_students')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_projects')),
    sa.UniqueConstraint('class_id', 'student_id', name=op.f('uq_projects_class_id_student_id'))
    )
    op.create_index(op.f('ix_projects_student_id'), 'projects', ['student_id'], unique=False)
    op.create_table('insights',
    sa.Column('project_id', sa.Integer(), nullable=False),
    sa.Column('progress_before', sa.Text(), nullable=False),
    sa.Column('progress_after', sa.Text(), nullable=False),
    sa.Column('strengths', sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), 'postgresql'), nullable=False),
    sa.Column('impact', sa.Text(), nullable=False),
    sa.Column('impact_evidence', sa.Text(), nullable=False),
    sa.Column('impact_status', sa.String(length=16), server_default='suggested', nullable=False),
    sa.Column('sensitive_terms', sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), 'postgresql'), server_default='[]', nullable=False),
    sa.Column('feels_valuable', sa.Boolean(), nullable=True),
    sa.Column('ai_source', sa.String(length=80), nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("impact_status IN ('suggested', 'confirmed', 'removed')", name=op.f('ck_insights_valid_impact_status')),
    sa.ForeignKeyConstraint(['project_id'], ['projects.id'], name=op.f('fk_insights_project_id_projects')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_insights')),
    sa.UniqueConstraint('project_id', name=op.f('uq_insights_project_id'))
    )
    op.create_table('posts',
    sa.Column('project_id', sa.Integer(), nullable=False),
    sa.Column('slug', sa.String(length=120), nullable=True),
    sa.Column('audience', sa.String(length=16), nullable=False),
    sa.Column('origin', sa.String(length=16), nullable=False),
    sa.Column('status', sa.String(length=24), server_default='draft', nullable=False),
    sa.Column('purpose', sa.String(length=24), nullable=False),
    sa.Column('tone', sa.String(length=24), nullable=False),
    sa.Column('wish', sa.Text(), server_default='', nullable=False),
    sa.Column('confirmed_terms', sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), 'postgresql'), server_default='[]', nullable=False),
    sa.Column('ai_calls', sa.Integer(), server_default='0', nullable=False),
    sa.Column('active_seconds', sa.Integer(), nullable=True),
    sa.Column('consented_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("audience IN ('public', 'internal')", name=op.f('ck_posts_valid_audience')),
    sa.CheckConstraint("origin IN ('invited', 'self')", name=op.f('ck_posts_valid_origin')),
    sa.CheckConstraint("status <> 'published' OR consented_at IS NOT NULL", name=op.f('ck_posts_published_with_consent')),
    sa.CheckConstraint("status IN ('draft', 'company_review', 'marketing_review', 'changes_requested', 'published', 'withdrawn')", name=op.f('ck_posts_valid_status')),
    sa.ForeignKeyConstraint(['project_id'], ['projects.id'], name=op.f('fk_posts_project_id_projects')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_posts')),
    sa.UniqueConstraint('project_id', name=op.f('uq_posts_project_id')),
    sa.UniqueConstraint('slug', name=op.f('uq_posts_slug'))
    )
    op.create_index(op.f('ix_posts_status_audience'), 'posts', ['status', 'audience'], unique=False)
    op.create_table('praises',
    sa.Column('project_id', sa.Integer(), nullable=False),
    sa.Column('lecturer_id', sa.Integer(), nullable=False),
    sa.Column('text', sa.Text(), nullable=False),
    sa.Column('signed_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['lecturer_id'], ['staff_members.id'], name=op.f('fk_praises_lecturer_id_staff_members')),
    sa.ForeignKeyConstraint(['project_id'], ['projects.id'], name=op.f('fk_praises_project_id_projects')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_praises')),
    sa.UniqueConstraint('project_id', name=op.f('uq_praises_project_id'))
    )
    op.create_index(op.f('ix_praises_lecturer_id'), 'praises', ['lecturer_id'], unique=False)
    op.create_table('share_links',
    sa.Column('project_id', sa.Integer(), nullable=False),
    sa.Column('token', sa.String(length=64), nullable=False),
    sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('opened_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['project_id'], ['projects.id'], name=op.f('fk_share_links_project_id_projects')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_share_links')),
    sa.UniqueConstraint('project_id', name=op.f('uq_share_links_project_id')),
    sa.UniqueConstraint('token', name=op.f('uq_share_links_token'))
    )
    op.create_table('post_versions',
    sa.Column('post_id', sa.Integer(), nullable=False),
    sa.Column('channel', sa.String(length=16), nullable=False),
    sa.Column('title', sa.String(length=200), nullable=False),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['post_id'], ['posts.id'], name=op.f('fk_post_versions_post_id_posts')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_post_versions')),
    sa.UniqueConstraint('post_id', 'channel', name=op.f('uq_post_versions_post_id_channel'))
    )
    op.create_table('reactions',
    sa.Column('post_id', sa.Integer(), nullable=False),
    sa.Column('kind', sa.String(length=16), nullable=False),
    sa.Column('visitor_id', sa.String(length=36), nullable=False),
    sa.Column('sender_name', sa.String(length=80), server_default='', nullable=False),
    sa.Column('message', sa.Text(), server_default='', nullable=False),
    sa.Column('seen_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("kind IN ('save', 'thanks')", name=op.f('ck_reactions_valid_kind')),
    sa.ForeignKeyConstraint(['post_id'], ['posts.id'], name=op.f('fk_reactions_post_id_posts')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_reactions')),
    sa.UniqueConstraint('post_id', 'kind', 'visitor_id', name=op.f('uq_reactions_post_id_kind_visitor_id'))
    )
    op.create_table('reviews',
    sa.Column('post_id', sa.Integer(), nullable=False),
    sa.Column('staff_id', sa.Integer(), nullable=False),
    sa.Column('decision', sa.String(length=24), nullable=False),
    sa.Column('reason', sa.String(length=24), nullable=True),
    sa.Column('note', sa.Text(), server_default='', nullable=False),
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("decision IN ('approved', 'changes_requested', 'taken_down')", name=op.f('ck_reviews_valid_decision')),
    sa.CheckConstraint("reason IN ('data_leak', 'quality', 'company_policy')", name=op.f('ck_reviews_valid_reason')),
    sa.ForeignKeyConstraint(['post_id'], ['posts.id'], name=op.f('fk_reviews_post_id_posts')),
    sa.ForeignKeyConstraint(['staff_id'], ['staff_members.id'], name=op.f('fk_reviews_staff_id_staff_members')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_reviews'))
    )
    op.create_index(op.f('ix_reviews_post_id'), 'reviews', ['post_id'], unique=False)
    op.create_index(op.f('ix_reviews_staff_id'), 'reviews', ['staff_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_reviews_staff_id'), table_name='reviews')
    op.drop_index(op.f('ix_reviews_post_id'), table_name='reviews')
    op.drop_table('reviews')
    op.drop_table('reactions')
    op.drop_table('post_versions')
    op.drop_table('share_links')
    op.drop_index(op.f('ix_praises_lecturer_id'), table_name='praises')
    op.drop_table('praises')
    op.drop_index(op.f('ix_posts_status_audience'), table_name='posts')
    op.drop_table('posts')
    op.drop_table('insights')
    op.drop_index(op.f('ix_projects_student_id'), table_name='projects')
    op.drop_table('projects')
    op.drop_index(op.f('ix_classes_lecturer_id'), table_name='classes')
    op.drop_index(op.f('ix_classes_company_id'), table_name='classes')
    op.drop_index(op.f('ix_classes_assistant_id'), table_name='classes')
    op.drop_table('classes')
    op.drop_index(op.f('ix_staff_members_company_id'), table_name='staff_members')
    op.drop_table('staff_members')
    op.drop_table('students')
    op.drop_table('companies')
