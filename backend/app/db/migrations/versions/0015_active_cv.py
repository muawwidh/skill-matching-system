"""Active CV: the candidate profile names the CV used for matching (supersedes D041).

Revision ID: 0015_active_cv
Revises: 0014_candidate_language_level

`active_cv_id` is nullable; deleting the CV sets it to NULL (the application
then activates the newest remaining CV). Backfill: each profile's most recently
uploaded CV. Profiles with one CV keep exactly the same matching input.
"""
from alembic import op
import sqlalchemy as sa

revision = "0015_active_cv"
down_revision = "0014_candidate_language_level"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("candidate_profiles", sa.Column("active_cv_id", sa.Uuid(), nullable=True))
    op.create_foreign_key("fk_candidate_profiles_active_cv", "candidate_profiles", "cv_documents",
                          ["active_cv_id"], ["id"], ondelete="SET NULL")
    op.execute("""
        UPDATE candidate_profiles AS p SET active_cv_id = (
            SELECT c.id FROM cv_documents AS c WHERE c.candidate_profile_id = p.id
            ORDER BY c.created_at DESC, c.id::text DESC LIMIT 1)
    """)


def downgrade() -> None:
    op.drop_constraint("fk_candidate_profiles_active_cv", "candidate_profiles", type_="foreignkey")
    op.drop_column("candidate_profiles", "active_cv_id")
