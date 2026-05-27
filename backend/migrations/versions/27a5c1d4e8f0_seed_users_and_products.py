"""seed users and products

Revision ID: 27a5c1d4e8f0
Revises: 06071249db32
Create Date: 2026-05-27

"""

from __future__ import annotations

from typing import Sequence, Union

import random
import string

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "27a5c1d4e8f0"
down_revision: Union[str, Sequence[str], None] = "06071249db32"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_SEED_PWD_PREFIX = "seeded:"
_RNG_SEED = 20260527


def _rand_token(rng: random.Random, n: int) -> str:
    alphabet = string.ascii_lowercase + string.digits
    return "".join(rng.choice(alphabet) for _ in range(n))


def upgrade() -> None:
    bind = op.get_bind()
    rng = random.Random(_RNG_SEED)

    users = sa.table(
        "users",
        sa.column("id", sa.Integer),
        sa.column("name", sa.String),
        sa.column("username", sa.String),
        sa.column("email", sa.String),
        sa.column("pwd_hash", sa.String),
    )

    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
        sa.column("name", sa.String),
        sa.column("price", sa.Integer),
        sa.column("quantity", sa.Integer),
        sa.column("user_id", sa.Integer),
    )

    max_user_id = bind.execute(
        sa.text("SELECT COALESCE(MAX(id), 0) FROM users")
    ).scalar_one()
    max_product_id = bind.execute(
        sa.text("SELECT COALESCE(MAX(id), 0) FROM products")
    ).scalar_one()

    first_names = [
        "Ava",
        "Mia",
        "Noah",
        "Liam",
        "Emma",
        "Olivia",
        "Ethan",
        "Lucas",
        "Zoe",
        "Leah",
        "Nora",
        "Aria",
        "Owen",
        "Theo",
        "Ryan",
        "Ivy",
        "Ella",
        "Maya",
        "Jude",
        "Leo",
    ]
    last_names = [
        "Lee",
        "Kim",
        "Patel",
        "Chen",
        "Ng",
        "Singh",
        "Garcia",
        "Brown",
        "Taylor",
        "Martin",
        "Clark",
        "Walker",
        "Hall",
        "Young",
        "King",
        "Wright",
        "Scott",
        "Green",
        "Baker",
        "Adams",
    ]
    email_domains = ["abc.com", "email.com", "mail.com", "box.io", "inbox.co"]

    usernames_used: set[str] = set()
    emails_used: set[str] = set()

    user_rows: list[dict] = []
    next_user_id = int(max_user_id) + 1
    for i in range(100):
        fn = rng.choice(first_names)
        ln = rng.choice(last_names)
        name = f"{fn} {ln}"

        base = (fn[0] + ln).lower()
        suffix = ""
        while True:
            username = f"{base}{suffix}"
            if username not in usernames_used:
                usernames_used.add(username)
                break
            suffix = str(rng.randint(1, 999))

        domain = rng.choice(email_domains)
        # keep local-part short but unique
        local = username[:10]
        email = f"{local}@{domain}"
        if email in emails_used:
            email = f"{local}{rng.randint(1, 999)}@{domain}"
        emails_used.add(email)

        user_rows.append(
            {
                "id": next_user_id + i,
                "name": name,
                "username": username,
                "email": email,
                "pwd_hash": f"{_SEED_PWD_PREFIX}{_rand_token(rng, 24)}",
            }
        )

    op.bulk_insert(users, user_rows)

    adjectives = [
        "Classic",
        "Compact",
        "Premium",
        "Eco",
        "Smart",
        "Portable",
        "Ergonomic",
        "Minimal",
        "Durable",
        "Sleek",
        "Everyday",
        "Soft",
        "Heavy-Duty",
        "Lightweight",
        "Pro",
        "Essential",
    ]
    materials = [
        "Bamboo",
        "Leather",
        "Steel",
        "Aluminum",
        "Cotton",
        "Wool",
        "Ceramic",
        "Glass",
        "Silicone",
        "Wood",
        "Canvas",
        "Nylon",
    ]
    nouns = [
        "Mug",
        "Notebook",
        "Backpack",
        "Desk Lamp",
        "Phone Stand",
        "Cable",
        "Water Bottle",
        "Headphones",
        "Keyboard",
        "Mouse Pad",
        "Travel Kit",
        "Wallet",
        "Socks",
        "Planner",
        "Organizer",
        "Pen Set",
        "Lunch Box",
        "Bottle Brush",
        "Screen Cleaner",
        "Charging Dock",
        "Power Bank",
        "Throw Blanket",
        "Kitchen Towel",
    ]
    variants = [
        "Set",
        "Bundle",
        "Edition",
        "Pack",
        "Kit",
        "Series",
        "Model",
        "Plus",
        "Mini",
        "XL",
    ]

    def product_name() -> str:
        # bias towards 2-4 word names that look like real catalog items
        roll = rng.random()
        if roll < 0.25:
            return f"{rng.choice(adjectives)} {rng.choice(nouns)}"
        if roll < 0.6:
            return f"{rng.choice(materials)} {rng.choice(nouns)}"
        if roll < 0.85:
            return (
                f"{rng.choice(adjectives)} {rng.choice(materials)} {rng.choice(nouns)}"
            )
        return f"{rng.choice(adjectives)} {rng.choice(nouns)} {rng.choice(variants)}"

    product_rows: list[dict] = []
    next_product_id = int(max_product_id) + 1
    product_id = next_product_id

    def flush_products() -> None:
        nonlocal product_rows
        if product_rows:
            op.bulk_insert(products, product_rows)
            product_rows = []

    for u in user_rows:
        uid = u["id"]
        for _ in range(1000):
            product_rows.append(
                {
                    "id": product_id,
                    "name": product_name(),
                    "price": rng.randint(5, 5000),
                    "quantity": rng.randint(0, 200),
                    "user_id": uid,
                }
            )
            product_id += 1
            if len(product_rows) >= 5000:
                flush_products()

    flush_products()

    # If SERIAL/IDENTITY sequences exist, bump them to the inserted max.
    bind.execute(sa.text("""
            SELECT setval(pg_get_serial_sequence('users','id'),
                          GREATEST((SELECT COALESCE(MAX(id), 0) FROM users), 1),
                          true)
            WHERE pg_get_serial_sequence('users','id') IS NOT NULL
            """))
    bind.execute(sa.text("""
            SELECT setval(pg_get_serial_sequence('products','id'),
                          GREATEST((SELECT COALESCE(MAX(id), 0) FROM products), 1),
                          true)
            WHERE pg_get_serial_sequence('products','id') IS NOT NULL
            """))


def downgrade() -> None:
    bind = op.get_bind()
    # Delete in FK-safe order: products then users.
    bind.execute(
        sa.text("""
            DELETE FROM products
            WHERE user_id IN (
              SELECT id FROM users WHERE pwd_hash LIKE :pfx
            )
            """),
        {"pfx": f"{_SEED_PWD_PREFIX}%"},
    )
    bind.execute(
        sa.text("DELETE FROM users WHERE pwd_hash LIKE :pfx"),
        {"pfx": f"{_SEED_PWD_PREFIX}%"},
    )
