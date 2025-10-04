"""
========================================================================================
                                movie_storage_sql.py
========================================================================================
Persistent storage operations for the Movie App using SQLite.

Features:
- CRUD operations for movies: add, update, delete, list.
- Supports per-user movie collections.
- Each movie includes: title, year, IMDb rating, and poster URL.
- User management: add users, list users, retrieve user by name.
- Database schema stored in 'data/movies.db'.

Author: Abhisakh Sarma
========================================================================================
"""
import os
import requests
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv

# Database configuration
DB_URL = "sqlite:///data/movies.db"
engine = create_engine(DB_URL, echo=False)  # set echo=True for SQL debug

# Load .env and API key
load_dotenv()
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
if not OMDB_API_KEY:
    raise ValueError("OMDb API key not found. Please set OMDB_API_KEY in .env")

# ======================================================================================
#   Auto Migration & Table Setup
# ======================================================================================

def ensure_tables():
    """Ensure both users and movies tables exist with the correct schema."""
    with engine.begin() as connection:
        # Create users table if not exists
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """))

        # Create movies table if not exists
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                year INTEGER NOT NULL,
                rating REAL NOT NULL,
                poster TEXT
            )
        """))

        # Check for user_id column in movies table
        inspector = inspect(engine)
        columns = [col["name"] for col in inspector.get_columns("movies")]

        if "user_id" not in columns:
            print(" Updating database schema: adding user_id column to movies...")
            connection.execute(text("ALTER TABLE movies ADD COLUMN user_id INTEGER DEFAULT 1"))
            connection.commit()
            print(" user_id column added successfully.")

        # Add foreign key constraint if not already there (SQLite won’t enforce easily)
        # This is just informational; SQLite won't retroactively enforce constraints
        # but we logically maintain referential integrity in code.

        # Column for movie notes
        if "note" not in columns:
            print(" Updating database schema: adding note column to movies...")
            connection.execute(text("ALTER TABLE movies ADD COLUMN note TEXT DEFAULT ''"))
            print(" note column added successfully.")
        # Column for IMDb link
        if "imdb_id" not in columns:
            print(" Updating database schema: adding imdb_id column to movies...")
            connection.execute(text("ALTER TABLE movies ADD COLUMN imdb_id TEXT DEFAULT ''"))
            print(" imdb_id column added successfully.")



# Ensure tables exist on import
ensure_tables()

# ======================================================================================
#   CRUD Operations
# ======================================================================================

def get_movies(user_id):
    """Retrieve all movies belonging to a specific user."""
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT title, year, rating, poster, note, imdb_id FROM movies WHERE user_id = :uid"),
            {"uid": user_id}
        )
        movies = result.fetchall()

    return {
        row[0]: {"year": row[1],
                 "rating": row[2],
                 "poster": row[3],
                 "note": row[4],
                 "imdb_id": row[5]}
        for row in movies
    }


def add_movie(title, year, rating, user_id, poster=None, imdb_id=None):
    """Add a new movie to a specific user's collection."""
    if not imdb_id:
        try:
            api_key = OMDB_API_KEY
            response = requests.get(
                "https://www.omdbapi.com/",
                params={"t": title, "apikey": api_key}
            )
            data = response.json()
            if data.get("Response") == "True":
                imdb_id = data.get("imdbID", "")
                if not poster:
                    poster = data.get("Poster", "")
            else:
                print(f" IMDb data not found for '{title}'.")
        except Exception as e:
            print(f" Error fetching IMDb data for '{title}': {e}")

    with engine.begin() as connection:
        try:
            connection.execute(
                text("""
                INSERT INTO movies (title, year, rating, poster, user_id, imdb_id)
                VALUES (:title, :year, :rating, :poster, :uid, :imdb_id)
                """),
                {
                    "title": title,
                    "year": year,
                    "rating": rating,
                    "poster": poster,
                    "uid": user_id,
                    "imdb_id": imdb_id,
                },
            )
            print(f" Movie '{title}' added successfully for user_id {user_id}.")
        except IntegrityError:
            print(f" Movie '{title}' already exists for this user.")
        except Exception as e:
            print(f" Error adding movie '{title}': {e}")



def delete_movie(title, user_id):
    """Delete a movie belonging to a specific user."""
    with engine.begin() as connection:
        result = connection.execute(
            text("DELETE FROM movies WHERE title = :title AND user_id = :uid"),
            {"title": title, "uid": user_id}
        )

    if result.rowcount:
        print(f" Movie '{title}' deleted successfully.")
    else:
        print(f" Movie '{title}' not found for this user.")


def update_movie(title, rating=None, user_id=None, note=None):
    """Update rating and/or note for a user's movie."""
    set_clauses = []
    params = {"title": title, "uid": user_id}

    if rating is not None:
        set_clauses.append("rating = :rating")
        params["rating"] = rating
    if note is not None:
        set_clauses.append("note = :note")
        params["note"] = note

    if not set_clauses:
        return  # nothing to update

    set_sql = ", ".join(set_clauses)
    query = f"UPDATE movies SET {set_sql} WHERE title = :title AND user_id = :uid"

    with engine.begin() as connection:
        result = connection.execute(text(query), params)

    if result.rowcount:
        print(f" Movie '{title}' updated successfully.")
    else:
        print(f" Movie '{title}' not found for this user.")


# ======================================================================================
#   User Management
# ======================================================================================

def add_user(name):
    """Create a new user. Does nothing if the user already exists."""
    with engine.begin() as connection:
        try:
            connection.execute(
                text("INSERT INTO users (name) VALUES (:name)"),
                {"name": name}
            )
            print(f" User '{name}' created successfully.")
        except IntegrityError:
            print(f" User '{name}' already exists.")


def get_user_by_name(name):
    """Return user dict {'id': int, 'name': str} by name, or None if not found."""
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT id, name FROM users WHERE name = :name"),
            {"name": name}
        ).fetchone()
    if result:
        return {"id": result[0], "name": result[1]}
    return None


def list_users():
    """Return all users as a list of dicts [{'id': int, 'name': str}, ...]."""
    with engine.connect() as connection:
        result = connection.execute(text("SELECT id, name FROM users"))
        users = result.fetchall()
    return [{"id": row[0], "name": row[1]} for row in users]


def get_or_create_user(name):
    """Return user_id, creating the user if they don’t exist."""
    user = get_user_by_name(name)
    if user:
        return user["id"]
    add_user(name)
    user = get_user_by_name(name)
    return user["id"]

# #--------------------------------------------------------------
# #----------------------Databse Backfilling--------------------
# def backfill_imdb_ids():
#     """Fetch IMDb IDs for movies that have empty imdb_id."""
#     with engine.begin() as connection:
#         result = connection.execute(
#             text("SELECT id, title FROM movies WHERE imdb_id IS NULL OR imdb_id = ''")
#         )
#         movies = result.fetchall()

#         for movie_id, title in movies:
#             try:
#                 response = requests.get(
#                     "https://www.omdbapi.com/",
#                     params={"t": title, "apikey": OMDB_API_KEY},
#                     timeout=6
#                 )
#                 data = response.json()
#                 imdb_id = data.get("imdbID", "")
#                 if imdb_id:
#                     connection.execute(
#                         text("UPDATE movies SET imdb_id = :imdb_id WHERE id = :mid"),
#                         {"imdb_id": imdb_id, "mid": movie_id}
#                     )
#                     print(f"Backfilled IMDb ID for '{title}' → {imdb_id}")
#                 else:
#                     print(f"IMDb not found for '{title}'")
#             except Exception as e:
#                 print(f"Error fetching IMDb ID for '{title}': {e}")

# if __name__ == "__main__":
#     print("Running IMDb ID backfill process...")
#     backfill_imdb_ids()
#     print("Done!")
