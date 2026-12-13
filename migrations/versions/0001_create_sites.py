from alembic import op
import sqlalchemy as sa


revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "sites",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
        ),
        sa.Column(
            "url",
            sa.Text(),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    op.create_table(
        "user_sites",
        sa.Column(
            "user_id",
            sa.Uuid(),
            primary_key=True,
        ),
        sa.Column(
            "site_id",
            sa.Integer(),
            sa.ForeignKey(
                "sites.id",
                ondelete="CASCADE",
            ),
            primary_key=True,
        ),
    )


def downgrade():
    op.drop_table("user_sites")
    op.drop_table("sites")