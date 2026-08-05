"""
===============================================================================
movies.py
---------
Command-Line Interface (CLI) for the Movie App with user profiles.

Features:
- User Profiles: Select or create profiles; each user's movies are stored separately.
- Movie Management: Add movies via OMDb API, delete, update, and list movies.
- Movie Analytics: View stats, generate rating histograms, search, sort, and filter movies.
- Personalized Website: Generate a static HTML page for each user's movie collection.

Environment:
- Requires OMDB_API_KEY to be set in a .env file at the project root.
- SQLite database stores user and movie data in the 'data' folder.

Project Structure:
.
├── LICENSE
├── .env                       # Contains  OMDb API key
├── _static/
│   ├── index_template.html    # Template used for HTML website
│   └── style.css              # Styling for the generated website
├── data/
│   └── movies.db              # SQLite database
├── index.html                 # Generated website file (per user)
├── movies.py                    # CLI application
├── requirements.txt           # Python dependencies
└── storage/
    └── movie_storage_sql.py   # Database logic & OMDb integration

Install dependencies:
--------------------
pip install -r requirements.txt

Author: Patrick Mashegwana
===============================================================================
"""

import os
import difflib
import random
import pycountry
from dotenv import load_dotenv
from storage import movie_storage_sql as movie_storage

# ANSI color codes
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
RESET = "\033[0m"

load_dotenv()


# -----------------------------
# Country Flag Helper
# -----------------------------
def country_to_flag(country_name):
    """
    Convert a country name or a comma-separated list of countries into corresponding emoji flags.

    Handles:
    - Standard country names recognized by pycountry
    - Common aliases like "USA", "UK", "Korea, South"
    - Multiple countries (e.g., "USA, Canada") → returns all flags separated by space
    Parameters:
        country_name (str): The country name(s) to convert. Can be a single name or multiple separated by commas.

    Returns:
        str: A string of emoji flag(s) corresponding to the country name(s). Unrecognized names are skipped.
    """

    if not country_name:
        return ""

    # Split multiple countries
    parts = [c.strip() for c in country_name.split(",")]
    flags = []

    aliases = {
        "USA": "United States",
        "U.S.A.": "United States",
        "US": "United States",
        "United States of America": "United States",
        "UK": "United Kingdom",
        "U.K.": "United Kingdom",
        "England": "United Kingdom",
        "Scotland": "United Kingdom",
        "Wales": "United Kingdom",
        "N. Ireland": "United Kingdom",
        "Russia": "Russian Federation",
        "Korea, South": "South Korea",
        "South Korea": "South Korea",
        "North Korea": "North Korea",
        "Iran": "Iran, Islamic Republic of",
        "Viet Nam": "Vietnam",
        "Syria": "Syrian Arab Republic",
        "Bolivia": "Bolivia, Plurinational State of",
        "Tanzania": "Tanzania, United Republic of",
        "Moldova": "Moldova, Republic of",
        "Venezuela": "Venezuela, Bolivarian Republic of",
        "Brunei": "Brunei Darussalam",
        "Laos": "Lao People's Democratic Republic",
        "Palestine": "Palestine, State of",
        "Czechia": "Czech Republic",
        "Congo": "Congo, The Democratic Republic of the",
        "DR Congo": "Congo, The Democratic Republic of the",
        "Ivory Coast": "Côte d'Ivoire",
        "Republic of the Congo": "Congo",
        "Swaziland": "Eswatini",
    }

    for c in parts:
        c = aliases.get(c, c)
        try:
            country = pycountry.countries.get(name=c)
            if not country:
                country = pycountry.countries.search_fuzzy(c)[0]
            code = country.alpha_2.upper()
            flag = "".join(chr(0x1F1E6 + ord(ch) - ord("A")) for ch in code)
            flags.append(flag)
        except Exception:
            continue

    return " ".join(flags)


# -----------------------------
# User Login
# -----------------------------
def user_login():
    """Prompt user to select or create a profile."""
    users = movie_storage.list_users()
    print(f"{CYAN}Welcome to the Movie App! 🎬{RESET}\n")

    if not users:
        print(f"{YELLOW}No users found. Let's create your first profile.{RESET}")
        while True:
            name = input("Enter your name: ").strip()
            if not name:
                print(f"{RED}Name cannot be empty.{RESET}")
                continue
            movie_storage.add_user(name)
            user = movie_storage.get_user_by_name(name)
            return user['id'], user['name']

    while True:
        print(f"{CYAN}Select a user:{RESET}")
        for i, u in enumerate(users, start=1):
            print(f"{i}. {u['name']}")
        print(f"{len(users) + 1}. Create new user")

        choice = input(f"{YELLOW}Enter choice: {RESET}").strip()
        if not choice.isdigit():
            print(f"{RED}Please enter a number.{RESET}")
            continue
        choice = int(choice)

        if 1 <= choice <= len(users):
            user = users[choice - 1]
            print(f"{GREEN}Welcome back, {user['name']}!{RESET}")
            return user['id'], user['name']

        if choice == len(users) + 1:
            while True:
                name = input(f"{YELLOW}Enter new username: {RESET}").strip()
                if not name:
                    print(f"{RED}Name cannot be empty.{RESET}")
                    continue
                movie_storage.add_user(name)
                user = movie_storage.get_user_by_name(name)
                return user['id'], user['name']

        print(f"{RED}Invalid choice. Try again.{RESET}")


# -----------------------------
# Movie Functions
# -----------------------------
def return_movie_list(user_id):
    movies = movie_storage.get_movies(user_id)
    count = len(movies)
    print(f"{GREEN}{count} movies in total{RESET}")
    if count == 0:
        print(f"{RED}No movies to display.{RESET}")
        return
    for title, val in movies.items():
        print(f"{title} ({val['year']}): {val['rating']:.1f}")


def add_movie(user_id):
    while True:
        title_input = input(f"{YELLOW}Enter movie title to add (or 'q' to quit): {RESET}").strip()
        if title_input.lower() in ("q", "quit", "exit"):
            print(f"{YELLOW}Add movie cancelled.{RESET}")
            return
        if not title_input:
            print(f"{RED}Movie title cannot be empty.{RESET}")
            continue
        movie_storage.add_movie(title_input, user_id=user_id)
        return


def update_movie(user_id):
    movies = movie_storage.get_movies(user_id)
    while True:
        name = input(f"{YELLOW}Enter movie name to update (or 'q' to quit): {RESET}").strip()
        if name.lower() in ("q", "quit", "exit"):
            print(f"{YELLOW}Update cancelled.{RESET}")
            return
        if not name:
            print(f"{RED}Movie title cannot be empty.{RESET}")
            continue

        matched = next((m for m in movies if m.lower() == name.lower()), None)
        if not matched:
            print(f"{RED}Movie '{name}' doesn't exist!{RESET}")
            continue

        while True:
            rating_input = input(f"{YELLOW}Enter new movie rating (0-10) or leave blank to skip: {RESET}").strip()
            if not rating_input:
                rating = None
                break
            try:
                rating = float(rating_input)
                if 0 <= rating <= 10:
                    break
                print(f"{RED}Rating should be 0-10.{RESET}")
            except ValueError:
                print(f"{RED}Rating must be a number.{RESET}")

        note = input(f"{YELLOW}Enter a note for this movie (or leave blank): {RESET}").strip()
        movie_storage.update_movie(matched, rating, user_id, note)
        return


def delete_movie(user_id):
    movies = movie_storage.get_movies(user_id)
    while True:
        name = input(f"{YELLOW}Enter movie name to delete (or 'q' to quit): {RESET}").strip()
        if name.lower() in ("q", "quit", "exit"):
            print(f"{YELLOW}Delete cancelled.{RESET}")
            return
        if not name:
            print(f"{RED}Movie title cannot be empty.{RESET}")
            continue

        matched = next((m for m in movies if m.lower() == name.lower()), None)
        if not matched:
            print(f"{RED}Movie '{name}' doesn't exist!{RESET}")
            continue

        confirm = input(f"{YELLOW}Are you sure you want to delete '{matched}'? (y/n): {RESET}").strip().lower()
        if confirm == "y":
            movie_storage.delete_movie(matched, user_id)
        else:
            print(f"{YELLOW}Delete cancelled.{RESET}")
        return


def stats_movie(user_id):
    movies = movie_storage.get_movies(user_id)
    if not movies:
        print(f"{RED}No movies to show stats.{RESET}")
        return
    ratings = [m["rating"] for m in movies.values()]
    rating_avg = sum(ratings) / len(ratings)
    ratings_sorted = sorted(ratings)
    n = len(ratings_sorted)
    median = (ratings_sorted[n // 2] if n % 2 == 1
              else (ratings_sorted[n // 2 - 1] + ratings_sorted[n // 2]) / 2)
    highest_rating = max(movies.values(), key=lambda m: m["rating"])
    lowest_rating = min(movies.values(), key=lambda m: m["rating"])
    highest_movies = [t for t, v in movies.items() if v["rating"] == highest_rating["rating"]]
    lowest_movies = [t for t, v in movies.items() if v["rating"] == lowest_rating["rating"]]

    print(f"{GREEN}Total movies: {len(movies)}{RESET}")
    print(f"{GREEN}Average rating: {rating_avg:.1f}{RESET}")
    print(f"{GREEN}Median rating: {median:.1f}{RESET}")
    print(f"{GREEN}Highest rating: {highest_rating['rating']:.1f} - {', '.join(highest_movies)}{RESET}")
    print(f"{GREEN}Lowest rating: {lowest_rating['rating']:.1f} - {', '.join(lowest_movies)}{RESET}")


def random_movie(user_id):
    movies = movie_storage.get_movies(user_id)
    if not movies:
        print(f"{RED}No movies in the database.{RESET}")
        return
    title = random.choice(list(movies.keys()))
    movie = movies[title]
    print(f"{GREEN}Random movie:{RESET} {title} ({movie['year']}): {movie['rating']:.1f}")


def search_movie(user_id):
    movies = movie_storage.get_movies(user_id)
    if not movies:
        print(f"{RED}No movies to search.{RESET}")
        return

    term = input(f"{YELLOW}Enter movie name to search: {RESET}").strip()
    if not term:
        print(f"{RED}Search term cannot be empty.{RESET}")
        return

    found = False
    exact = [t for t in movies if t.lower() == term.lower()]
    if exact:
        print(f"{GREEN}Exact match found:{RESET}")
        for t in exact:
            m = movies[t]
            print(f"{t} ({m['year']}): {m['rating']:.1f}")
        found = True

    substr = [t for t in movies if term.lower() in t.lower() and t not in exact]
    if substr:
        print(f"\n{GREEN}Titles containing '{term}':{RESET}")
        for t in substr:
            m = movies[t]
            print(f"{t} ({m['year']}): {m['rating']:.1f}")
        found = True

    close_lower = difflib.get_close_matches(term.lower(), [t.lower() for t in movies], n=5, cutoff=0.4)
    close = [t for t in movies if t.lower() in close_lower and t not in exact + substr]
    if close:
        print(f"\n{GREEN}Similar titles:{RESET}")
        for t in close:
            m = movies[t]
            print(f"{t} ({m['year']}): {m['rating']:.1f}")
        found = True

    if not found:
        print(f"{RED}No matching movies found for '{term}'.{RESET}")


def movies_sorted_by_rating(user_id):
    movies = movie_storage.get_movies(user_id)
    if not movies:
        print(f"{RED}No movies in the database.{RESET}")
        return
    sorted_movies = sorted(movies.items(), key=lambda x: x[1]["rating"], reverse=True)
    print(f"{GREEN}Movies sorted by rating:{RESET}")
    for title, val in sorted_movies:
        print(f"{title} ({val['year']}): {val['rating']:.1f}")


def movies_sorted_by_year(user_id):
    movies = movie_storage.get_movies(user_id)
    if not movies:
        print(f"{RED}No movies in the database.{RESET}")
        return
    sorted_movies = sorted(movies.items(), key=lambda x: x[1]["year"], reverse=True)
    print(f"{GREEN}Movies sorted by year:{RESET}")
    for title, val in sorted_movies:
        print(f"{title} ({val['year']}): {val['rating']:.1f}")


def filter_movies(user_id):
    movies = movie_storage.get_movies(user_id)
    if not movies:
        print(f"{RED}No movies to filter.{RESET}")
        return

    print(f"{YELLOW}Enter filter criteria. Leave blank to skip.{RESET}")
    while True:
        min_rating_input = input(f"{YELLOW}Minimum rating (0-10): {RESET}").strip()
        if not min_rating_input:
            min_rating = None
            break
        try:
            min_rating = float(min_rating_input)
            if 0 <= min_rating <= 10:
                break
            print(f"{RED}Rating must be 0-10.{RESET}")
        except ValueError:
            print(f"{RED}Invalid input.{RESET}")

    while True:
        start_year_input = input(f"{YELLOW}Start year (4 digits): {RESET}").strip()
        if not start_year_input:
            start_year = None
            break
        if start_year_input.isdigit() and len(start_year_input) == 4:
            start_year = int(start_year_input)
            break
        print(f"{RED}Invalid year.{RESET}")

    while True:
        end_year_input = input(f"{YELLOW}End year (4 digits): {RESET}").strip()
        if not end_year_input:
            end_year = None
            break
        if end_year_input.isdigit() and len(end_year_input) == 4:
            end_year = int(end_year_input)
            break
        print(f"{RED}Invalid year.{RESET}")

    filtered = {}
    for title, val in movies.items():
        if ((min_rating is None or val["rating"] >= min_rating) and
                (start_year is None or val["year"] >= start_year) and
                (end_year is None or val["year"] <= end_year)):
            filtered[title] = val

    if not filtered:
        print(f"{RED}No movies matched the filter.{RESET}")
        return

    print(f"{GREEN}Filtered movies:{RESET}")
    for title, val in filtered.items():
        print(f"{title} ({val['year']}): {val['rating']:.1f}")


def movie_histogram(filename, user_id):
    import matplotlib.pyplot as plt

    movies = movie_storage.get_movies(user_id)
    if not movies:
        print(f"{RED}No movies to create histogram.{RESET}")
        return

    ratings = [m["rating"] for m in movies.values()]
    plt.hist(ratings, bins=10, edgecolor="black")
    plt.title("Distribution of Movie Ratings")
    plt.xlabel("Rating")
    plt.ylabel("Number of Movies")
    plt.savefig(f"{filename}.png")
    plt.close()
    print(f"{GREEN}Histogram saved to '{filename}.png'{RESET}")


def generate_website(user_id, username):
    template_file = "_static/index_template.html"
    output_file = f"{username}.html"
    css_path = "_static/style.css"

    try:
        with open(template_file, "r", encoding="utf-8") as f:
            template = f.read()
    except FileNotFoundError:
        print(f"{RED}Template '{template_file}' not found.{RESET}")
        return

    template = template.replace('<link rel="stylesheet" href="style.css"/>', f'<link rel="stylesheet" href="{css_path}"/>')

    movies = movie_storage.get_movies(user_id)
    if not movies:
        movie_grid = "<p>No movies available</p>"
    else:
        items = []
        for title, val in movies.items():
            poster = val.get("poster", "")
            year = val.get("year", "")
            note = val.get("note", "")
            rating = val.get("rating", "")
            imdb_id = val.get("imdb_id", "")
            country = val.get("country", "")
            flag = country_to_flag(country) if country else ""
            imdb_link = f"https://www.imdb.com/title/{imdb_id}" if imdb_id else "#"

            movie_html = (
                f'<li class="movie" title="{note}">'
                f'<a href="{imdb_link}" target="_blank">'
                f'<img class="movie-poster" src="{poster}" alt="{title} Poster"/>'
                f'</a>'
                f'<div class="movie-title">{title} {flag}</div>'
                f'<div class="movie-year">({year}) ⭐ {rating}</div>'
                f"</li>"
            )
            items.append(movie_html)
        movie_grid = "\n".join(items)

    website_html = template.replace("__TEMPLATE_TITLE__", f"{username}'s Movies")\
                           .replace("__TEMPLATE_MOVIE_GRID__", movie_grid)

    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(website_html)
        print(f"{GREEN}Website generated: {output_file}{RESET}")
    except Exception as e:
        print(f"{RED}Error writing '{output_file}': {e}{RESET}")


# -----------------------------
# Main CLI Loop
# -----------------------------
def main():
    active_user_id, active_username = user_login()
    print(f"\n{CYAN}Hello, {active_username}! Manage your movie collection below.{RESET}\n")

    while True:
        print(f"""
        {CYAN}********** My Movies Database **********{RESET}
                ---------------------------
                        {YELLOW}Menu:{RESET}
                ---------------------------
                {CYAN}0. Exit
                1. List movies
                2. Add movie
                3. Delete movie
                4. Update movie
                5. Stats
                6. Random movie
                7. Search movie
                8. Movies sorted by rating
                9. Movies sorted by year
                10. Filter movies
                11. Create Rating Histogram
                12. Generate Website
                13. Switch user{RESET}
               ------------------------------
        """)
        choice = input(f"{YELLOW}Enter choice (0–13): {RESET}").strip()

        if choice == "13":
            active_user_id, active_username = user_login()
            print(f"{GREEN}Switched to user: {active_username}{RESET}")
            continue

        if not choice.isdigit():
            print(f"{RED}Invalid choice. Please enter a number.{RESET}")
            continue
        choice = int(choice)

        if choice == 0:
            print(f"{GREEN}Goodbye, {active_username}!{RESET}")
            break
        elif choice == 1:
            return_movie_list(active_user_id)
        elif choice == 2:
            add_movie(active_user_id)
        elif choice == 3:
            delete_movie(active_user_id)
        elif choice == 4:
            update_movie(active_user_id)
        elif choice == 5:
            stats_movie(active_user_id)
        elif choice == 6:
            random_movie(active_user_id)
        elif choice == 7:
            search_movie(active_user_id)
        elif choice == 8:
            movies_sorted_by_rating(active_user_id)
        elif choice == 9:
            movies_sorted_by_year(active_user_id)
        elif choice == 10:
            filter_movies(active_user_id)
        elif choice == 11:
            while True:
                filename = input(f"{YELLOW}Filename (without .png) or 'q' to cancel: {RESET}").strip()
                if filename.lower() in ("q", "quit", "exit"):
                    print(f"{YELLOW}Histogram cancelled.{RESET}")
                    break
                if not filename:
                    print(f"{RED}Filename cannot be empty.{RESET}")
                    continue
                movie_histogram(filename, active_user_id)
                break
        elif choice == 12:
            generate_website(active_user_id, active_username)
        else:
            print(f"{RED}Invalid choice. Please try again.{RESET}")


if __name__ == "__main__":
    main()
