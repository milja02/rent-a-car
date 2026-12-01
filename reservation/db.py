import os
from pathlib import Path

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from overlap import find_overlap

OPEN_STATUSES = ("created", "confirmed", "active")

pool = None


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
        INSERT INTO reservations
            (customer_id, vehicle_id, category, pickup_on, return_on, pickup_branch, quoted_price)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING *
        """,
        (
            data["customer_id"], data["vehicle_id"], data["category"],
            data["pickup_on"], data["return_on"], data["pickup_branch"], data["quoted_price"],
        ),
    )


def update_trip(reservation_id, data):
    return one(
        """
        UPDATE reservations
        SET category = %s, pickup_on = %s, return_on = %s, quoted_price = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING *
        """,
        (
            data["category"], data["pickup_on"], data["return_on"],
            data["quoted_price"], reservation_id,
        ),
    )


def update_branch(reservation_id, branch):
    return one(
        """
        UPDATE reservations
        SET pickup_branch = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING *
        """,
        (branch, reservation_id),
    )


def update_status(reservation_id, status):
    return one(
        """
        UPDATE reservations
        SET status = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING *
        """,
        (status, reservation_id),
    )


def get(reservation_id):
    return one("SELECT * FROM reservations WHERE id = %s", (reservation_id,))


def list_reservations(status, customer_id, page, page_size):
    where = "WHERE 1=1"
    args = []
    if status:
        args.append(status)
        where += " AND status = %s"
    if customer_id is not None:
        args.append(customer_id)
        where += " AND customer_id = %s"
    with pool.connection() as conn:
        count = conn.execute(
            f"SELECT COUNT(*) AS count FROM reservations {where}", args
        ).fetchone()["count"]
        rows = conn.execute(
            f"""
            SELECT * FROM reservations {where}
            ORDER BY id LIMIT %s OFFSET %s
            """,
            [*args, page_size, (page - 1) * page_size],
        ).fetchall()
        conn.commit()
    return [as_json(row) for row in rows], count


def open_bookings(vehicle_id):
    with pool.connection() as conn:
        rows = conn.execute(
            """
            SELECT id, pickup_on, return_on
            FROM reservations
            WHERE vehicle_id = %s AND status = ANY(%s)
            """,
            (vehicle_id, list(OPEN_STATUSES)),
        ).fetchall()
        conn.commit()
    return rows


def is_taken(vehicle_id, pickup_on, return_on, ignore_id=None):
    return find_overlap(open_bookings(vehicle_id), pickup_on, return_on, ignore_id) is not None


def delete(reservation_id):
    return removed("DELETE FROM reservations WHERE id = %s AND status = 'cancelled'", (reservation_id,))


def delete_cancelled_for_customer(customer_id):
    return removed(
        "DELETE FROM reservations WHERE customer_id = %s AND status = 'cancelled'",
        (customer_id,),
    )


def one(sql, args):
    try:
        with pool.connection() as conn:
            row = conn.execute(sql, args).fetchone()
            conn.commit()
    except psycopg.errors.CheckViolation as err:
        raise ValueError("Invalid reservation data.") from err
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
    data["pickup_on"] = data["pickup_on"].isoformat()
    data["return_on"] = data["return_on"].isoformat()
    data["quoted_price"] = float(data["quoted_price"])
    data["created_at"] = data["created_at"].isoformat()
    data["updated_at"] = data["updated_at"].isoformat()
    return data


def env(key):
    value = os.environ.get(key)
    if not value:
        raise SystemExit(f"environment variable {key} is required")
    return value
