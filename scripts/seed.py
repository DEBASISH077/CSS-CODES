import time

from sqlalchemy import func, insert, select

import app.models  # noqa: F401
from app.core import Base, SessionLocal, engine, utcnow
from app.models import Customer

TOTAL_ROWS = 100_000
BATCH_SIZE = 10_000
COUNTRIES = ("IN", "US", "UK", "DE", "SG")
STATUSES = ("active", "active", "active", "inactive", "bounced")


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    start = time.perf_counter()

    with SessionLocal() as db:
        existing = db.scalar(select(func.count(Customer.id))) or 0
        if existing >= TOTAL_ROWS:
            print(f"Already seeded with {existing:,} customers.")
            return

        now = utcnow()
        to_create = TOTAL_ROWS - existing
        for offset in range(existing + 1, existing + to_create + 1, BATCH_SIZE):
            end = min(offset + BATCH_SIZE, existing + to_create + 1)
            rows = [
                {
                    "email": f"seed_user_{i}@example.com",
                    "first_name": f"First{i}",
                    "last_name": f"Last{i}",
                    "phone": f"+919000{i:06d}",
                    "status": STATUSES[i % len(STATUSES)],
                    "country": COUNTRIES[i % len(COUNTRIES)],
                    "custom_attributes": {"tier": "pro" if i % 5 == 0 else "free"},
                    "created_at": now,
                    "updated_at": now,
                    "deleted_at": None,
                }
                for i in range(offset, end)
            ]
            db.execute(insert(Customer), rows)
            db.commit()

    elapsed = time.perf_counter() - start
    print(f"Seeded {TOTAL_ROWS:,} customers in {elapsed:.2f}s.")


if __name__ == "__main__":
    seed()
