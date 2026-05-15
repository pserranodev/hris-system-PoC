"""
Mock data seed script — run once to populate the database.
Usage: python seed.py  (from the backend/ directory)
"""
import asyncio
import os
from datetime import date, timedelta
from dotenv import load_dotenv
import bcrypt
from persistence.adapters.postgresql.adapter import PostgreSQLAdapter


def _hash(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

load_dotenv()

DATABASE_URL = (
    f"postgresql+asyncpg://"
    f"{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
    f"@{os.environ['DB_HOST']}:{os.environ.get('DB_PORT', '5432')}"
    f"/{os.environ['DB_NAME']}"
)

TODAY = date.today()


async def seed():
    db = PostgreSQLAdapter(DATABASE_URL)

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------
    # Passwords: admin→admin123  hr→hr123  manager→manager123
    for email, password, role in [
        ("admin@flink.com",   "admin123",   "admin"),
        ("hr@flink.com",      "hr123",      "hr"),
        ("manager@flink.com", "manager123", "manager"),
    ]:
        await db.execute(
            "INSERT INTO users (email, password_hash, role) VALUES (:email, :hash, :role) "
            "ON CONFLICT (email) DO UPDATE SET password_hash = EXCLUDED.password_hash",
            {"email": email, "hash": _hash(password), "role": role},
        )
    print("✓ users")

    # ------------------------------------------------------------------
    # Employees
    # ------------------------------------------------------------------
    employees = [
        ("Ana",     "García",     "ana.garcia@flink.com",     "+41 600 111 222", "Marketing Manager",  "Marketing"),
        ("Carlos",  "López",      "carlos.lopez@flink.com",   "+41 600 333 444", "Software Engineer",  "Engineering"),
        ("María",   "Rodríguez",  "maria.rodriguez@flink.com","+41 600 555 666", "HR Specialist",      "People"),
        ("David",   "Martínez",   "david.martinez@flink.com", "+41 600 777 888", "Sales Director",     "Sales"),
        ("Lucía",   "Fernández",  "lucia.fernandez@flink.com","+41 600 999 000", "Product Designer",   "Product"),
    ]
    for first, last, email, phone, position, dept in employees:
        await db.execute("""
            INSERT INTO employees (first_name, last_name, email, phone, position, department, hire_date)
            VALUES (:first, :last, :email, :phone, :position, :dept, :hire_date)
            ON CONFLICT (email) DO NOTHING
        """, {
            "first": first, "last": last, "email": email, "phone": phone,
            "position": position, "dept": dept,
            "hire_date": TODAY - timedelta(days=365 * 2),
        })
    print("✓ employees")

    # ------------------------------------------------------------------
    # Contracts (fetch employee ids first)
    # ------------------------------------------------------------------
    rows = await db.fetch_all("SELECT id, email FROM employees ORDER BY id")
    emp = {r["email"]: r["id"] for r in rows}

    contracts = [
        # (employee_email, title, salary, vacation_days, notice_days, end_date_offset_days)
        ("ana.garcia@flink.com",      "Marketing Manager",  42000, 25, 30,  45),   # expiring soon
        ("carlos.lopez@flink.com",    "Software Engineer",  48000, 25, 30,  None), # permanent
        ("maria.rodriguez@flink.com", "HR Specialist",      38000, 25, 30,  90),
        ("david.martinez@flink.com",  "Sales Director",     55000, 28, 60,  15),   # urgent
        ("lucia.fernandez@flink.com", "Product Designer",   44000, 25, 30,  120),
    ]
    for email, title, salary, vac, notice, offset in contracts:
        end_date = TODAY + timedelta(days=offset) if offset else None
        await db.execute("""
            INSERT INTO contracts
                (employee_id, title, start_date, end_date, salary, vacation_days_per_year, notice_period_days)
            VALUES
                (:eid, :title, :start, :end, :salary, :vac, :notice)
        """, {
            "eid": emp[email], "title": title,
            "start": TODAY - timedelta(days=365),
            "end": end_date, "salary": salary, "vac": vac, "notice": notice,
        })
    print("✓ contracts")

    # ------------------------------------------------------------------
    # Vacation requests
    # ------------------------------------------------------------------
    vacation_data = [
        ("ana.garcia@flink.com",      TODAY + timedelta(days=10), TODAY + timedelta(days=14), "approved"),
        ("carlos.lopez@flink.com",    TODAY + timedelta(days=20), TODAY + timedelta(days=24), "pending"),
        ("maria.rodriguez@flink.com", TODAY - timedelta(days=30), TODAY - timedelta(days=26), "approved"),
        ("david.martinez@flink.com",  TODAY + timedelta(days=5),  TODAY + timedelta(days=7),  "rejected"),
        ("lucia.fernandez@flink.com", TODAY + timedelta(days=30), TODAY + timedelta(days=34), "pending"),
    ]
    for email, start, end, status in vacation_data:
        days = (end - start).days + 1
        await db.execute("""
            INSERT INTO vacation_requests
                (employee_id, start_date, end_date, days_requested, status)
            VALUES
                (:eid, :start, :end, :days, :status)
        """, {
            "eid": emp[email], "start": start,
            "end": end, "days": days, "status": status,
        })
    print("✓ vacation_requests")

    # ------------------------------------------------------------------
    # Emergency contacts
    # ------------------------------------------------------------------
    emergency_data = [
        ("ana.garcia@flink.com",      "Pedro García",    "Spouse",  "+34 611 111 111", "pedro@email.com"),
        ("carlos.lopez@flink.com",    "Laura López",     "Sister",  "+34 622 222 222", "laura@email.com"),
        ("maria.rodriguez@flink.com", "Juan Rodríguez",  "Father",  "+34 633 333 333", None),
        ("david.martinez@flink.com",  "Sofía Martínez",  "Spouse",  "+34 644 444 444", "sofia@email.com"),
        ("lucia.fernandez@flink.com", "Rosa Fernández",  "Mother",  "+34 655 555 555", None),
    ]
    for email, name, rel, phone, ec_email in emergency_data:
        await db.execute("""
            INSERT INTO emergency_contacts (employee_id, name, relationship, phone_number, email)
            VALUES (:eid, :name, :rel, :phone, :email)
        """, {
            "eid": emp[email], "name": name, "rel": rel,
            "phone": phone, "email": ec_email,
        })
    print("✓ emergency_contacts")

    print("\nSeed completed.")


if __name__ == "__main__":
    asyncio.run(seed())
