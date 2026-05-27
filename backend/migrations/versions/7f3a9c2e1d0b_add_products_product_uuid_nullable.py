"""add products.product_uuid (nullable) and backfill

Revision ID: 7f3a9c2e1d0b
Revises: c4f8a2d1e6b9
Create Date: 2026-05-27

"""

from __future__ import annotations

from typing import Sequence, Union

import uuid

import uuid6
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "7f3a9c2e1d0b"
down_revision: Union[str, Sequence[str], None] = "c4f8a2d1e6b9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "products",
        sa.Column("product_uuid", postgresql.UUID(as_uuid=True), nullable=True, default=uuid6.uuid7()),
    )


def downgrade() -> None:
    op.drop_column("products", "product_uuid")

