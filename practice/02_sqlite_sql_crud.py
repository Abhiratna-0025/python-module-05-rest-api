"""
Module 05 - Practice 02: SQLite Database Setup & CRUD Operations Using Parameterized SQL
"""

from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "practice_users.db"


def get_connection(db_file: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS interns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            track TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        );
        """
    )
    conn.commit()


def create_intern(conn: sqlite3.Connection, name: str, email: str, track: str) -> int:
    cursor = conn.execute(
        "INSERT INTO interns (name, email, track) VALUES (?, ?, ?);",
        (name, email, track),
    )
    conn.commit()
    return int(cursor.lastrowid)


def read_all_interns(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT id, name, email, track, active FROM interns ORDER BY id;").fetchall()
    return [dict(row) for row in rows]


def update_intern_track(conn: sqlite3.Connection, intern_id: int, new_track: str) -> bool:
    cursor = conn.execute(
        "UPDATE interns SET track = ? WHERE id = ?;",
        (new_track, intern_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_intern(conn: sqlite3.Connection, intern_id: int) -> bool:
    cursor = conn.execute("DELETE FROM interns WHERE id = ?;", (intern_id,))
    conn.commit()
    return cursor.rowcount > 0


def run_sql_crud_demo() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    with get_connection() as conn:
        init_schema(conn)

        # CREATE
        id1 = create_intern(conn, "Abhiratna", "abhiratna@example.com", "Python Backend")
        id2 = create_intern(conn, "Sneha Sharma", "sneha@example.com", "Data Engineering")
        print(f"Inserted Intern IDs: {id1}, {id2}")

        # READ
        print("\nAfter INSERT:", read_all_interns(conn))

        # UPDATE
        update_intern_track(conn, id1, "Full-Stack Python & FastAPI")
        print("\nAfter UPDATE:", read_all_interns(conn))

        # DELETE
        delete_intern(conn, id2)
        print("\nAfter DELETE:", read_all_interns(conn))


if __name__ == "__main__":
    run_sql_crud_demo()
