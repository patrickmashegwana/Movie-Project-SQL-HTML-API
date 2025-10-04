"""
========================================================================================
                                movie_storage_sql.py
========================================================================================
Persistent storage operations for the movie database application using SQLite.
Now supports multiple user profiles — each user has their own movie collection.

* Movie table + User table

Author: Abhisakh Sarma
========================================================================================
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

# ---------------------------------------------------------------------
# Database configuration
# ---------------------------------------------------------------------
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "movies.db")
DB_URL = f"sqlite:///{os.path.abspath(DB_PATH)}"
engine = create_engine(DB_URL, echo=False)  # echo=True for debugging

# ---------------------------------------------------------------------
# Create users and movies tables
# ---------------------------------------------------------------------
with engine.connect() as connection:
    connection.execute(text("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """))
    connection.execute(text("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            year INTEGER,
            rating REAL,
            poster TEXT,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """))
    connection.commit()

# ---------------------------------------------------------------------
# User Management
# ---------------------------------------------------------------------
def get_users():
    """Return a list of all users as [{'id': int, 'name': str}, ...]."""
    with engine.connect() as connection:
        result = connection.execute(text("SELECT id, name FROM users ORDER BY name"))
        return [{"id": row[0], "name": row[1]} for row in result.fetchall()]


def add_user(name):
    """Add a new user profile."""
    try:
        with engine.begin() as connection:
            connection.execute(
                text("INSERT INTO users (name) VALUES (:name)"),
                {"name": name}
            )
        print(f"User '{name}' created successfully.")
    except IntegrityError:
        print(f"User '{name}' already exists.")
    except Exception as e:
        print(f"Error creating user '{name}': {e}")


def get_user_by_name(name):
    """Return user record (id, name) by name, or None if not found."""
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT id, name FROM users WHERE name = :name"),
            {"name": name}
        ).fetchone()
    return {"id": result[0], "name": result[1]} if result else None


# ---------------------------------------------------------------------
# Movie Management (now user-aware)
# ---------------------------------------------------------------------
def get_movies(user_id):
    """Retrieve all movies for a specific user."""
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT title, year, rating, poster FROM movies WHERE user_id = :uid"),
            {"uid": user_id}
        )
        movies = result.fetchall()
    return {
        row[0]: {"year": row[1], "rating": row[2], "poster": row[3]}
        for row in movies
    }


def add_movie(title, year, rating, user_id, poster=None):
    """Add a new movie for a specific user."""
    with engine.begin() as connection:
        try:
            connection.execute(
                text("""
                    INSERT INTO movies (title, year, rating, poster, user_id)
                    VALUES (:title, :year, :rating, :poster, :uid)
                """),
                {"title": title, "year": year, "rating": rating,
                 "poster": poster, "uid": user_id}
            )
            print(f"Movie '{title}' added successfully.")
        except IntegrityError:
            print(f"Movie '{title}' already exists for this user.")
        except Exception as e:
            print(f"Error adding movie '{title}': {e}")


def delete_movie(title, user_id):
    """Delete a movie belonging to a specific user."""
    with engine.begin() as connection:
        result = connection.execute(
            text("DELETE FROM movies WHERE title = :title AND user_id = :uid"),
            {"title": title, "uid": user_id}
        )
    if result.rowcount:
        print(f"Movie '{title}' deleted successfully.")
    else:
        print(f"Movie '{title}' not found for this user.")


def update_movie(title, rating, user_id):
    """Update a movie rating for a specific user."""
    with engine.begin() as connection:
        result = connection.execute(
            text("""
                UPDATE movies
                SET rating = :rating
                WHERE title = :title AND user_id = :uid
            """),
            {"rating": rating, "title": title, "uid": user_id}
        )
    if result.rowcount:
        print(f"Movie '{title}' rating updated.")
    else:
        print(f"Movie '{title}' not found for this user.")
