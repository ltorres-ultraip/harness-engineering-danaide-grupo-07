"""Crear tabla inicial de tickets de MDA-1."""

from alembic import op
import sqlalchemy as sa


revision = "0001_create_tickets"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "tickets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("cliente", sa.String(255), nullable=False),
        sa.Column("categoria", sa.String(255), nullable=False),
        sa.Column("prioridad", sa.String(7), nullable=False),
        sa.Column("titulo", sa.String(200), nullable=False),
        sa.Column("descripcion", sa.String(32_767), nullable=False),
        sa.Column("fecha_creacion", sa.DateTime(timezone=True), nullable=False),
        sa.Column("estado", sa.String(7), nullable=False),
        sa.Column("nivel_soporte", sa.Integer(), nullable=False),
        sa.Column("asignacion", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_tickets"),
    )


def downgrade():
    op.drop_table("tickets")
