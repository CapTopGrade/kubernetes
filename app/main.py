import os
import time
from typing import List

import psycopg2
from flask import Flask, jsonify
from psycopg2.extras import RealDictCursor


DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "contacts")
DB_USER = os.getenv("DB_USER", "cloud")
DB_PASSWORD = os.getenv("DB_PASSWORD", "cloudpass")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )


def wait_for_db(max_attempts: int = 12, delay_seconds: float = 1.5) -> None:
    """Retry until the database is reachable so the API can start cleanly."""
    for attempt in range(1, max_attempts + 1):
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
            print("Database connection established.")
            return
        except psycopg2.Error as exc:
            print(f"Database not ready (attempt {attempt}/{max_attempts}): {exc}")
            time.sleep(delay_seconds)
    raise RuntimeError("Database is not ready after multiple attempts.")


def fetch_contacts() -> List[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, email, city FROM contacts ORDER BY id;")
            rows = cur.fetchall()
    return rows


app = Flask(__name__)


@app.route("/healthz", methods=["GET"])
def healthcheck():
    return jsonify({"status": "ok"})


@app.route("/contacts", methods=["GET"])
def contacts():
    try:
        data = fetch_contacts()
        return jsonify({"count": len(data), "items": data})
    except psycopg2.Error as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    wait_for_db()
    app.run(host="0.0.0.0", port=8000)
