"""
========================================================================================
                                movie_storage_sql.py
========================================================================================
Persistent storage operations for the movie database application using SQLite.
Supports CRUD operations and includes a poster URL for each movie.

Author: Abhisakh Sarma
========================================================================================
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

# === Paths ===
# Get the directory of this file (storage/)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database file path (data/movies.db)
DB_PATH = os.path.join(BASE_DIR, "..", "data", "movies.db")
DB_URL = f"sqlite:///{DB_PATH}"

# Create the SQLAlchemy engine
engine = create_engine(DB_URL, echo=True)  # echo=True for debugging

# === Ensure movies table exists (with poster column) ===
with engine.connect() as connection:
    connection.execute(text("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE NOT NULL,
            year INTEGER NOT NULL,
            rating REAL NOT NULL,
            poster TEXT
        )
    """))
    connection.commit()


def get_movies():
    """
    Retrieve all movies from the database.

    Returns:
        dict: {
            "Movie Title": {"year": int, "rating": float, "poster": str},
            ...
        }
    """
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT title, year, rating, poster FROM movies")
        )
        movies = result.fetchall()

    return {
        row[0]: {"year": row[1], "rating": row[2], "poster": row[3]}
        for row in movies
    }


def add_movie(title, year, rating, poster=None):
    """
    Add a new movie to the database.

    Args:
        title (str): Movie title
        year (int): Release year
        rating (float): IMDb rating
        poster (str, optional): Poster URL
    """
    with engine.begin() as connection:
        try:
            connection.execute(
                text(
                    "INSERT INTO movies (title, year, rating, poster) "
                    "VALUES (:title, :year, :rating, :poster)"
                ),
                {"title": title, "year": year, "rating": rating, "poster": poster}
            )
            print(f"Movie '{title}' added successfully.")
        except IntegrityError:
            print(f"Movie '{title}' already exists.")
        except Exception as e:
            print(f"Error adding movie '{title}': {e}")


def delete_movie(title):
    """
    Delete a movie from the database.

    Args:
        title (str): Movie title
    """
    with engine.begin() as connection:
        result = connection.execute(
            text("DELETE FROM movies WHERE title = :title"),
            {"title": title}
        )

    if result.rowcount:
        print(f"Movie '{title}' deleted successfully.")
    else:
        print(f"Movie '{title}' not found.")


def update_movie(title, rating):
    """
    Update the rating of an existing movie.

    Args:
        title (str): Movie title
        rating (float): New rating
    """
    with engine.begin() as connection:
        result = connection.execute(
            text("UPDATE movies SET rating = :rating WHERE title = :title"),
            {"rating": rating, "title": title}
        )

    if result.rowcount:
        print(f"Movie '{title}' updated successfully.")
    else:
        print(f"Movie '{title}' not found.")
