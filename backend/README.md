app/
├── main.py
├── core/
│   ├── config.py
│   ├── security.py
│   ├── database.py
│   ├── exceptions.py
│   ├── logging.py
│   └── dependencies.py
│
├── api/
│   ├── router.py
│   └── v1/
│       ├── router.py
│       ├── users.py
│       ├── auth.py
│       └── posts.py
│
├── models/
│   ├── user.py
│   └── post.py
│
├── schemas/
│   ├── user.py
│   ├── auth.py
│   └── post.py
│
├── services/
│   ├── user_service.py
│   ├── auth_service.py
│   └── post_service.py
│
├── repositories/
│   ├── user_repository.py
│   └── post_repository.py
│
├── middleware/
│   ├── auth.py
│   └── request_logging.py
│
├── utils/
│   ├── pagination.py
│   ├── datetime.py
│   └── validators.py
│
├── tests/
│   ├── conftest.py
│   ├── test_users.py
│   └── test_auth.py
│
├── alembic/
│
└── .env

All the wiring of services is done in `dependencies.py`
Service files (with suffix `_service.py`) should never use Depends, they add everything they need in the init, which is then wired together in `dependencies.py`
When a new model is defined, make sure to import it inside `backend/app/models/__init__.py`, then import it in `app.migrations.env.py`
Running auto-migrations: `alembic revision --autogenerate -m "message"`
Running migration: `alembic upgrade head`