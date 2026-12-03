import sqlite3
from pathlib import Path
from typing import Any
import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = Path(__file__).parent / "books.db"
HEADERS = {
    "User-Agent": "AccuKnoxAssignment/1.0 (mehulchavan1111@gmail.com)"
}


def fetch_books(query: str = "artificial intelligence", limit: int = 10) -> list[dict[str, Any]]:
    """Fetch book metadata from the Open Library REST API with timeout and validation."""
    params = {
        "q": query,
        "fields": "title,author_name,first_publish_year",
        "limit": limit,
    }

    try:
        response = requests.get(API_URL, params=params, headers=HEADERS, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch data from Open Library API: {exc}") from exc

    raw_docs = payload.get("docs", [])
    cleaned_books: list[dict[str, Any]] = []

    for doc in raw_docs:
        title = str(doc.get("title", "")).strip()
        if not title:
            continue

        authors_raw = doc.get("author_name") or []
        author = ", ".join(str(a).strip() for a in authors_raw if str(a).strip()) or "Unknown"

        year = doc.get("first_publish_year")
        publication_year = int(year) if isinstance(year, int) else None

        cleaned_books.append(
            {
                "title": title,
                "author": author,
                "publication_year": publication_year,
            }
        )

    return cleaned_books


def init_database(conn: sqlite3.Connection) -> None:
    """Create the books table with a uniqueness constraint to prevent duplicate rows."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER,
            UNIQUE(title, author, publication_year)
        )
        """
    )
    conn.commit()


def store_books(conn: sqlite3.Connection, books: list[dict[str, Any]]) -> int:
    """Insert books using parameterized queries to prevent SQL injection."""
    cursor = conn.cursor()
    before_count = conn.total_changes

    cursor.executemany(
        """
        INSERT OR IGNORE INTO books (title, author, publication_year)
        VALUES (?, ?, ?)
        """,
        [(b["title"], b["author"], b["publication_year"]) for b in books],
    )
    conn.commit()
    return conn.total_changes - before_count


def display_books(conn: sqlite3.Connection) -> None:
    """Query and print all stored books from SQLite in a clean table."""
    rows = conn.execute(
        "SELECT id, title, author, publication_year FROM books ORDER BY id ASC"
    ).fetchall()

    print(f"\n{'ID':<4} | {'Year':<6} | {'Title':<42} | {'Author'}")
    print("-" * 92)
    for book_id, title, author, year in rows:
        year_str = str(year) if year is not None else "N/A"
        short_title = (title[:39] + "...") if len(title) > 42 else title
        short_author = (author[:32] + "...") if len(author) > 35 else author
        print(f"{book_id:<4} | {year_str:<6} | {short_title:<42} | {short_author}")
    print(f"\nTotal records stored in SQLite: {len(rows)}")


def main() -> None:
    print("Fetching books from Open Library REST API...")
    books = fetch_books(query="artificial intelligence", limit=10)
    print(f"Retrieved {len(books)} valid book records.")

    with sqlite3.connect(DB_PATH) as conn:
        init_database(conn)
        inserted = store_books(conn, books)
        print(f"Inserted {inserted} new records into '{DB_PATH.name}'.")
        display_books(conn)


if __name__ == "__main__":
    main()