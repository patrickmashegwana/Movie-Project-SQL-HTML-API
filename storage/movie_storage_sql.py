"""
===============================================================================
movies_storage_sql.py
---------------------
This module handles all database operations for the Movie App using SQLite and SQLAlchemy.
It supports:

- Creating and migrating tables (users, movies)

- CRUD operations (Add, Delete, Update, List movies)

- Integration with the OMDb API to fetch movie details (year, rating, poster, etc.)

- User management (add, fetch, list users)

- Ensures unique movie entries per user (by title)

- It acts as the data layer of the application — separating logic from user interaction.

Author: Patrick Mashegwana
===============================================================================
"""


import os
import requests
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv
import difflib

# ANSI color codes
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
RESET = "\033[0m"

# Database configuration
DB_URL = "sqlite:///data/movies.db"
engine = create_engine(DB_URL, echo=False)  # set echo=True for debug

load_dotenv()
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
if not OMDB_API_KEY:
    raise ValueError("OMDb API key not found. Please set OMDB_API_KEY in .env")

# ======================================================================================
# OMDb Fuzzy search helper...to help..when movies are not english
# ======================================================================================
def omdb_fuzzy_search(title, max_matches=3, cutoff=0.5):
    """Return list of tuples (Title, imdbID) of best fuzzy matches from OMDb search."""
    try:
        resp = requests.get(
            "https://www.omdbapi.com/",
            params={"s": title, "apikey": OMDB_API_KEY},
            timeout=6
        )
        data = resp.json()
        if data.get("Response") == "True" and data.get("Search"):
            all_titles = [(movie["Title"], movie["imdbID"]) for movie in data["Search"]]
            # Extract just titles for fuzzy matching
            titles = [t[0] for t in all_titles]
            matches = difflib.get_close_matches(title, titles, n=max_matches, cutoff=cutoff)
            # Return matched titles with imdbIDs
            return [(t, imdb) for t, imdb in all_titles if t in matches]
        else:
            return []
    except Exception as e:
        print(f"{RED}Error during fuzzy OMDb search for '{title}': {e}{RESET}")
        return []

# ======================================================================================
# Auto Migration & Table Setup
# ======================================================================================
def ensure_tables():
    """Ensure tables exist and schema is correct."""
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                year INTEGER NOT NULL,
                rating REAL NOT NULL,
                poster TEXT,
                user_id INTEGER DEFAULT 1,
                note TEXT DEFAULT '',
                imdb_id TEXT DEFAULT '',
                country TEXT DEFAULT ''
            )
        """))
        # Create unique index for (user_id, title)
        conn.execute(text("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_user_title ON movies(user_id, title)
        """))

ensure_tables()

# ======================================================================================
# CRUD Operations
# ======================================================================================

def get_movies(user_id):
    """Return all movies for a user (title: info)."""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT title, year, rating, poster, note, imdb_id, country FROM movies WHERE user_id = :uid"),
            {"uid": user_id}
        )
        movies = result.fetchall()
    return {
        row[0]: {"year": row[1], "rating": row[2], "poster": row[3],
                 "note": row[4], "imdb_id": row[5], "country": row[6]}
        for row in movies
    }

def add_movie(title, year=None, rating=None, user_id=None, poster=None, imdb_id=None, country=None):
    title_clean = title.strip()
    title_lower = title_clean.lower()

    if not all([year, rating, poster, imdb_id, country]):
        try:
            # Try exact title match first
            resp = requests.get(
                "https://www.omdbapi.com/",
                params={"t": title_clean, "apikey": OMDB_API_KEY},
                timeout=6
            )
            data = resp.json()

            if data.get("Response") != "True":
                print(f"{YELLOW}Exact match not found for '{title_clean}'. Trying fuzzy search...{RESET}")

                # Fuzzy search to get close matches
                matches = omdb_fuzzy_search(title_clean)
                if not matches:
                    print(f"{RED}No fuzzy match found for '{title_clean}' in OMDb. Movie will not be added.{RESET}")
                    return

                # If multiple matches, show options to user
                print("Did you mean:")
                for i, (mtitle, _) in enumerate(matches, start=1):
                    print(f"  {i}. {mtitle}")
                print("  0. Cancel")

                choice = input("Enter number to select or 0 to cancel: ").strip()
                if not choice.isdigit() or int(choice) not in range(len(matches) + 1):
                    print(f"{RED}Invalid choice. Aborting.{RESET}")
                    return
                choice = int(choice)
                if choice == 0:
                    print(f"{YELLOW}Cancelled adding movie.{RESET}")
                    return

                selected_title, selected_imdb_id = matches[choice - 1]

                # Fetch full details by IMDb ID
                resp = requests.get(
                    "https://www.omdbapi.com/",
                    params={"i": selected_imdb_id, "apikey": OMDB_API_KEY},
                    timeout=6
                )
                data = resp.json()
                if data.get("Response") != "True":
                    print(f"{RED}Failed to fetch full details for '{selected_title}'.{RESET}")
                    return

            # Extract movie details
            imdb_id = imdb_id or data.get("imdbID", "")
            poster = poster or data.get("Poster", "")
            country = country or data.get("Country", "")
            year = year or int(data.get("Year", 0))
            rating = rating or (
                float(data["imdbRating"]) if data.get("imdbRating") not in (None, "N/A") else 0.0
            )

        except Exception as e:
            print(f"{RED}Error contacting OMDb for '{title_clean}': {e}{RESET}")
            return

    # Save to DB
    with engine.begin() as conn:
        try:
            conn.execute(
                text("""
                    INSERT INTO movies (title, year, rating, poster, user_id, imdb_id, country)
                    VALUES (:title, :year, :rating, :poster, :uid, :imdb_id, :country)
                """),
                {
                    "title": title_lower,
                    "year": year or 0,
                    "rating": rating or 0.0,
                    "poster": poster or "",
                    "uid": user_id,
                    "imdb_id": imdb_id or "",
                    "country": country or "",
                }
            )
            print(f"{GREEN}Movie '{title_clean}' added successfully.{RESET}")
        except IntegrityError:
            print(f"{YELLOW}Movie '{title_clean}' already exists for this user.{RESET}")

def delete_movie(title, user_id):
    title_lower = title.strip().lower()
    with engine.begin() as conn:
        result = conn.execute(
            text("DELETE FROM movies WHERE user_id = :uid AND LOWER(title) = :title"),
            {"uid": user_id, "title": title_lower}
        )
    if result.rowcount:
        print(f"{GREEN}Movie '{title}' deleted successfully.{RESET}")
    else:
        print(f"{RED}Movie '{title}' not found for this user.{RESET}")

def update_movie(title, rating=None, user_id=None, note=None):
    title_lower = title.strip().lower()
    set_clauses = []
    params = {"title": title_lower, "uid": user_id}

    if rating is not None:
        set_clauses.append("rating = :rating")
        params["rating"] = rating
    if note is not None:
        set_clauses.append("note = :note")
        params["note"] = note
    if not set_clauses:
        return
    set_sql = ", ".join(set_clauses)
    query = f"UPDATE movies SET {set_sql} WHERE user_id = :uid AND LOWER(title) = :title"
    with engine.begin() as conn:
        result = conn.execute(text(query), params)
    if result.rowcount:
        print(f"{GREEN}Movie '{title}' updated successfully.{RESET}")
    else:
        print(f"{RED}Movie '{title}' not found for this user.{RESET}")

# ======================================================================================
# User Management
# ======================================================================================

def add_user(name):
    with engine.begin() as conn:
        try:
            conn.execute(text("INSERT INTO users (name) VALUES (:name)"), {"name": name.strip()})
            print(f"{GREEN}User '{name}' created successfully.{RESET}")
        except IntegrityError:
            print(f"{RED}User '{name}' already exists.{RESET}")

def get_user_by_name(name):
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id, name FROM users WHERE name = :name"), {"name": name.strip()}).fetchone()
    if result:
        return {"id": result[0], "name": result[1]}
    return None

def list_users():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id, name FROM users")).fetchall()
    return [{"id": row[0], "name": row[1]} for row in result]
