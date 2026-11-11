"""motivos do score

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-11 00:50:00
"""
from alembic import op
import sqlalchemy as sa

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # server_default: SQLite exige valor para nova coluna NOT NULL em linhas existentes.
    op.add_column('opportunities', sa.Column('score_reasons', sa.Text(), nullable=False, server_default=''))


def downgrade() -> None:
    with op.batch_alter_table('opportunities') as batch:
        batch.drop_column('score_reasons')
