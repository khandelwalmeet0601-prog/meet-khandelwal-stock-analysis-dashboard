from src.database import get_connection


def add_to_watchlist(ticker):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO watchlist (ticker) VALUES (?)",
            (ticker,)
        )

        conn.commit()

    except Exception:
        pass

    finally:
        conn.close()


def get_watchlist():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ticker
        FROM watchlist
        ORDER BY created_at DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return [row[0] for row in rows]


def remove_from_watchlist(ticker):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM watchlist WHERE ticker = ?",
        (ticker,)
    )

    conn.commit()
    conn.close()