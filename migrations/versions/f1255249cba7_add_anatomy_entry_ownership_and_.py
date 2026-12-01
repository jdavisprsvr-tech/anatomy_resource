"""add anatomy entry ownership and timestamps

Revision ID: f1255249cba7
Revises: a818df274cb6
Create Date: 2026-11-25 11:14:35.682919
"""

from alembic import op
import sqlalchemy as sa


revision = 'f1255249cba7'
down_revision = 'a818df274cb6'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('anatomy_entries') as batch_op:
        batch_op.add_column(
            sa.Column('user_id', sa.Integer(), nullable=True)
        )
        batch_op.add_column(
            sa.Column(
                'created_at',
                sa.DateTime(),
                server_default=sa.text('CURRENT_TIMESTAMP'),
                nullable=False
            )
        )
        batch_op.add_column(
            sa.Column(
                'updated_at',
                sa.DateTime(),
                server_default=sa.text('CURRENT_TIMESTAMP'),
                nullable=False
            )
        )
        batch_op.create_foreign_key(
            'fk_anatomy_entries_user_id_users',
            'users',
            ['user_id'],
            ['id']
        )

    op.execute(
        sa.text(
            "UPDATE anatomy_entries SET user_id = 2 WHERE user_id IS NULL"
        )
    )

    with op.batch_alter_table('anatomy_entries') as batch_op:
        batch_op.alter_column(
            'user_id',
            existing_type=sa.Integer(),
            nullable=False
        )


def downgrade():
    with op.batch_alter_table('anatomy_entries') as batch_op:
        batch_op.drop_constraint(
            'fk_anatomy_entries_user_id_users',
            type_='foreignkey'
        )
        batch_op.drop_column('updated_at')
        batch_op.drop_column('created_at')
        batch_op.drop_column('user_id')
