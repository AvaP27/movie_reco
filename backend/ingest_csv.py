import pandas as pd
import sqlite3
from pathlib import Path

# =========================
# Robust Paths
# =========================
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

MOVIES_PATH = DATA_DIR / "movies.dat"
RATINGS_PATH = DATA_DIR / "movie_ratings.dat"
DB_PATH = DATA_DIR / "movies.db"

# =========================
# Ingestion Function
# =========================

def ingest_data():
    print("[INGEST] Starting data ingestion...")

    # Safety checks
    if not MOVIES_PATH.exists():
        raise FileNotFoundError(f"Missing file: {MOVIES_PATH}")

    if not RATINGS_PATH.exists():
        raise FileNotFoundError(f"Missing file: {RATINGS_PATH}")

    # Load .dat files
    movies = pd.read_csv(
        MOVIES_PATH,
        sep="::",
        engine="python",
        names=["movieId", "title", "genres"]
    )

    ratings = pd.read_csv(
        RATINGS_PATH,
        sep="::",
        engine="python",
        names=["userId", "movieId", "rating", "timestamp"]
    )

    # Create SQLite DB in /data folder
    conn = sqlite3.connect(DB_PATH)

    movies.to_sql("movies", conn, if_exists="replace", index=False)
    ratings.to_sql("ratings", conn, if_exists="replace", index=False)

    conn.close()
    print(f"[INGEST] SQLite database created at: {DB_PATH}")
