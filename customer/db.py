import os
from pathlib import Path

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

pool = None


class Conflict(Exception):
    """Email or licence number is already stored."""

    def __init__(self, field):
        self.field = field


def init():
    global pool
    if pool is not None:
        return
    info = make_conninfo(
        host=env("DB_HOST"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=env("DB_NAME"),
        user=env("DB_USER"),
        password=env("DB_PASSWORD"),
        sslmode="disable",
    )
    # Reuse a few connections instead of opening a new one on every request.
    pool = ConnectionPool(
        info,
        min_size=1,
        max_size=5,
        timeout=10,
        open=True,
        kwargs={"row_factory": dict_row},
    )
    with pool.connection() as conn:
        conn.execute("SELECT 1")


def migrate():
    sql = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with pool.connection() as conn:
        for statement in sql.split(";"):
            statement = statement.strip()
            if statement:
                conn.execute(statement)
        conn.commit()


def ping():
    with pool.connection() as conn:
        conn.execute("SELECT 1")


def insert(data):
    return one(
        """
        INSERT INTO customers
            (name, first_name, last_name, email, phone, licence_number, licence_expires_on, role, password_hash)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING *
        """,
        (
            data["name"], data["first_name"], data["last_name"], data["email"], data["phone"],
            data["licence_number"], data["licence_expires_on"], data["role"],
            data["password_hash"],
        ),
    )


def find_by_email(email):
    with pool.connection() as conn:
        row = conn.execute(
            "SELECT * FROM customers WHERE email = %s", (email,)
        ).fetchone()
        conn.commit()
    return dict(row) if row else None


def update(customer_id, data):
    return one(
        """
        UPDATE customers
        SET name = %s, first_name = %s, last_name = %s, email = %s, phone = %s,
            licence_number = %s, licence_expires_on = %s, role = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING *
        """,
        (
            data["name"], data["first_name"], data["last_name"], data["email"], data["phone"],
            data["licence_number"], data["licence_expires_on"], data["role"],
            customer_id,
        ),
    )


def update_licence(customer_id, number, expires):
    return one(
        """
        UPDATE customers
        SET licence_number = %s, licence_expires_on = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING *
        """,
        (number, expires, customer_id),
    )


def update_status(customer_id, status):
    return one(
        """
        UPDATE customers
        SET status = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING *
        """,
        (status, customer_id),
    )


def get(customer_id):
    return one("SELECT * FROM customers WHERE id = %s", (customer_id,))


def list_customers(status, role, page, page_size):
    where = "WHERE 1=1"
    args = []
    if status:
        args.append(status)
        where += " AND status = %s"
    if role:
        args.append(role)
        where += " AND role = %s"

    with pool.connection() as conn:
        count = conn.execute(
            f"SELECT COUNT(*) AS count FROM customers {where}", args
        ).fetchone()["count"]
        rows = conn.execute(
            f"""
            SELECT * FROM customers {where}
            ORDER BY id LIMIT %s OFFSET %s
            """,
            [*args, page_size, (page - 1) * page_size],
        ).fetchall()
        conn.commit()
    return [as_json(row) for row in rows], count


def delete(customer_id):
    return removed("DELETE FROM customers WHERE id = %s", (customer_id,))


def delete_by_email(email):
    return removed("DELETE FROM customers WHERE email = %s", (email,))


def one(sql, args):
    try:
        with pool.connection() as conn:
            row = conn.execute(sql, args).fetchone()
            conn.commit()
    except psycopg.errors.UniqueViolation as err:
        name = err.diag.constraint_name or ""
        if "email" in name:
            field = "email"
        elif "licence" in name:
            field = "licence_number"
        else:
            field = "value"
        raise Conflict(field) from err
    if row is None:
        return None
    return as_json(row)


def removed(sql, args):
    with pool.connection() as conn:
        cur = conn.execute(sql, args)
        conn.commit()
        return cur.rowcount > 0


def as_json(row):
    data = dict(row)
    data.pop("password_hash", None)
    data["licence_expires_on"] = data["licence_expires_on"].isoformat()
    data["created_at"] = data["created_at"].isoformat()
    data["updated_at"] = data["updated_at"].isoformat()
    return data


def env(key):
    value = os.environ.get(key)
    if not value:
        raise SystemExit(f"environment variable {key} is required")
    return value
