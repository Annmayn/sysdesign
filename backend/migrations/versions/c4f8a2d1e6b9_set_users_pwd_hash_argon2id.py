"""set users pwd_hash to argon2id

Revision ID: c4f8a2d1e6b9
Revises: 27a5c1d4e8f0
Create Date: 2026-05-27

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "c4f8a2d1e6b9"
down_revision: Union[str, Sequence[str], None] = "27a5c1d4e8f0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_ARGON2ID_HASH = "$argon2id$v=19$m=65536,t=3,p=4$HRFcWpGyNT/O5kkJYe72cw$vo8jP9ygajth6+kUI+pWbCEmiQz29PGFAnbY9q42ZwE"


def upgrade() -> None:
    op.execute(
        sa.text("UPDATE users SET pwd_hash = :h").bindparams(h=_ARGON2ID_HASH)
    )


def downgrade() -> None:
    # Not reversible: previous hashes are not recoverable.
    pass
