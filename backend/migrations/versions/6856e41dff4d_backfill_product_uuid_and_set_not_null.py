"""backfill product_uuid and set not null

Revision ID: 6856e41dff4d
Revises: 7f3a9c2e1d0b
Create Date: 2026-05-27 21:21:13.341015

"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

import uuid6


# revision identifiers, used by Alembic.
revision: str = "6856e41dff4d"
down_revision: Union[str, Sequence[str], None] = "7f3a9c2e1d0b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()

    product_ids = bind.execute(sa.text("SELECT id FROM products ORDER BY id")).scalars().all()
    for product_id in product_ids:
        bind.execute(
            sa.text("UPDATE products SET product_uuid = :uuid WHERE id = :id AND product_uuid IS NULL"),
            {"id": product_id, "uuid": uuid6.uuid7()},
        )

    op.alter_column("products", "product_uuid", nullable=False)


def downgrade() -> None:
    op.alter_column("products", "product_uuid", nullable=True)
