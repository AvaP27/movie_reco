import sqlite3
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =========================
# Paths (ROBUST)
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "movies.db"

# =========================
# DB Connection
# =========================
def get_connection():
    return sqlite3.connect(DB_PATH)


# =========================
# Query 1: Top Rated Movies
# =========================
def get_top_rated_movies(limit=10):
    sql = """
    SELECT m.title, ROUND(AVG(r.rating),2) AS avg_rating, m.genres
    FROM movies m
    JOIN ratings r ON m.movieId = r.movieId
    GROUP BY m.movieId
    HAVING COUNT(r.rating) > 10
    ORDER BY avg_rating DESC
    LIMIT ?;
    """
    conn = get_connection()
    rows = conn.execute(sql, (limit,)).fetchall()
    conn.close()
    return rows


# =========================
# Query 2: Top Movies by Genre
# =========================
def get_top_movies_by_genre(genre, limit=10):
    sql = """
    SELECT m.title, ROUND(AVG(r.rating),2) AS avg_rating, m.genres
    FROM movies m
    JOIN ratings r ON m.movieId = r.movieId
    WHERE m.genres LIKE '%' || ? || '%'
    GROUP BY m.movieId
    HAVING COUNT(r.rating) > 10
    ORDER BY avg_rating DESC
    LIMIT ?;
    """
    conn = get_connection()
    rows = conn.execute(sql, (genre, limit)).fetchall()
    conn.close()
    return rows


# =========================
# Query 3: Movies Similar to Given Movie
# =========================
def get_similar_movies(movie_title, limit=10):
    sql = """
    WITH target AS (
        SELECT genres FROM movies
        WHERE title LIKE '%' || ? || '%'
        LIMIT 1
    )
    SELECT title, genres
    FROM movies
    WHERE genres = (SELECT genres FROM target)
      AND title NOT LIKE '%' || ? || '%'
    LIMIT ?;
    """
    conn = get_connection()
    rows = conn.execute(sql, (movie_title, movie_title, limit)).fetchall()
    conn.close()
    return rows


# =========================
# Helper: Build Context Text
# =========================
def build_context(rows):
    context_lines = []
    for row in rows:
        if len(row) == 3:
            title, rating, genres = row
            context_lines.append(
                f"{title} | Genres: {genres} | Avg Rating: {rating}"
            )
        else:
            title, genres = row
            context_lines.append(
                f"{title} | Genres: {genres}"
            )
    return "\n".join(context_lines)


# =========================
# Main Router: Question → SQL
# =========================
def sql_query(user_question: str) -> dict:
    logger.info(f"[DB] Question received: {user_question}")

    if not DB_PATH.exists():
        logger.error(f"[DB] Database not found at {DB_PATH}")
        return {"found": False, "type": None, "data": None}

    q = user_question.lower()

    # ---------------------------
    # Intent 1: Top movies by genre
    # Examples:
    # "top comedy movies"
    # "best sci-fi movies"
    # ---------------------------
    genres_list = [
        "comedy", "action", "sci-fi",
        "drama", "romance", "thriller",
        "animation", "horror"
    ]

    for genre in genres_list:
        if genre in q and ("top" in q or "best" in q or "recommend" in q):
            logger.info(f"[DB] Intent detected: TOP_MOVIES_BY_GENRE → {genre}")
            rows = get_top_movies_by_genre(genre.capitalize())
            context = build_context(rows)
            return {"found": True, "type": "genre_top", "data": context}

    # ---------------------------
    # Intent 2: Similar movies
    # Examples:
    # "movies like interstellar"
    # "similar to titanic"
    # ---------------------------
    if "like" in q or "similar" in q:
        movie_title = user_question.split()[-1]
        logger.info(f"[DB] Intent detected: SIMILAR_MOVIES → {movie_title}")
        rows = get_similar_movies(movie_title)
        context = build_context(rows)
        return {"found": True, "type": "similar_movies", "data": context}

    # ---------------------------
    # Intent 3: Top rated movies
    # Examples:
    # "top movies"
    # "best movies"
    # ---------------------------
    if "top" in q or "best" in q:
        logger.info("[DB] Intent detected: TOP_RATED_MOVIES")
        rows = get_top_rated_movies()
        context = build_context(rows)
        return {"found": True, "type": "top_rated", "data": context}

    # ---------------------------
    # Fallback
    # ---------------------------
    logger.warning("[DB] No matching intent found")
    return {"found": False, "type": None, "data": None}

