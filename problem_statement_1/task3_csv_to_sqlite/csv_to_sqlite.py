import argparse
import csv
import re
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
DEFAULT_CSV = BASE_DIR / "sample_users.csv"
DEFAULT_DB = BASE_DIR / "users.db"

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
REQUIRED_COLUMNS = {"name", "email"}


def init_database(conn: sqlite3.Connection) -> None:
    """Create the users table with a unique normalized email constraint."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
        """
    )
    conn.commit()


def load_and_validate_csv(csv_path: Path) -> tuple[list[tuple[str, str]], list[str]]:
    """Read user records from CSV, validate required fields and email format."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    valid_rows: list[tuple[str, str]] = []
    rejected_logs: list[str] = []
    seen_emails: set[str] = set()

    with csv_path.open(mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing a header row.")

        normalized_headers = {h.strip().lower() for h in reader.fieldnames if h}
        missing_cols = REQUIRED_COLUMNS - normalized_headers
        if missing_cols:
            raise ValueError(f"CSV missing required column(s): {', '.join(sorted(missing_cols))}")

        for line_num, raw_row in enumerate(reader, start=2):
            row = {k.strip().lower(): (v.strip() if v else "") for k, v in raw_row.items() if k}
            name = row.get("name", "")
            email = row.get("email", "").lower()

            if not name:
                rejected_logs.append(f"Line {line_num}: Missing name (email='{email}')")
                continue

            if not EMAIL_REGEX.match(email):
                rejected_logs.append(f"Line {line_num}: Invalid email format ('{email}')")
                continue

            if email in seen_emails:
                rejected_logs.append(f"Line {line_num}: Duplicate email in CSV ('{email}')")
                continue

            seen_emails.add(email)
            valid_rows.append((name, email))

    return valid_rows, rejected_logs


def insert_users(conn: sqlite3.Connection, users: list[tuple[str, str]]) -> int:
    """Insert validated users atomically using parameterized queries."""
    before_changes = conn.total_changes
    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            users,
        )
    return conn.total_changes - before_changes


def display_users(conn: sqlite3.Connection) -> None:
    """Print all user records stored in SQLite."""
    rows = conn.execute("SELECT id, name, email FROM users ORDER BY id ASC").fetchall()

    print(f"\n{'ID':<4} | {'Name':<22} | {'Email'}")
    print("-" * 62)
    for user_id, name, email in rows:
        print(f"{user_id:<4} | {name:<22} | {email}")
    print(f"\nTotal users stored in SQLite: {len(rows)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and import user CSV data into SQLite.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Path to input CSV file.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to output SQLite DB.")
    args = parser.parse_args()

    print(f"Reading users from: {args.csv.name}")
    valid_users, rejected_logs = load_and_validate_csv(args.csv)

    if rejected_logs:
        print(f"\nSkipped {len(rejected_logs)} invalid/duplicate row(s):")
        for msg in rejected_logs:
            print(f"  - {msg}")

    with sqlite3.connect(args.db) as conn:
        init_database(conn)
        inserted = insert_users(conn, valid_users)
        print(f"\nInserted {inserted} new user(s) into '{args.db.name}'.")
        display_users(conn)


if __name__ == "__main__":
    main()