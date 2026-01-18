from backend.db import (
    get_top_rated_movies,
    get_top_movies_by_genre,
    get_similar_movies,
    build_context,
    sql_query
)
from backend.ingest_csv import ingest_data

def run_tests():
    print("\n--- 1) Top rated movies ---")
    rows = get_top_rated_movies(limit=5)
    print(build_context(rows))

    print("\n--- 2) Top Comedy movies ---")
    rows = get_top_movies_by_genre("Comedy", limit=5)
    print(build_context(rows))

    print("\n--- 3) Similar to 'Toy Story' ---")
    rows = get_similar_movies("Toy Story", limit=5)
    print(build_context(rows))

    print("\n--- 4) Router test: 'top comedy movies' ---")
    result = sql_query("top comedy movies")
    print(result)

if __name__ == "__main__":
    ingest_data()
    run_tests()
