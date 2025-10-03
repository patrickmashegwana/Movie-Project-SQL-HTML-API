"""
movies.py

Command-line interface for managing a movie database using SQLite and OMDb API.

Features:
- List movies
- Add movies using OMDb API
- Delete movies
- Update movie ratings
- Movie statistics
- Random movie selection
- Search movies (exact, substring, fuzzy)
- Sorting and filtering
- Rating histogram
- Generate website from template

Environment:
- OMDb API key must be stored in a .env file as OMDB_API_KEY

Author: [Abhisakh Sarma]
"""

import os
import difflib
import random
import requests
from storage import movie_storage_sql as movie_storage
from dotenv import load_dotenv

# ANSI color codes for CLI
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
RESET = "\033[0m"

OMDB_URL = "http://www.omdbapi.com/"

# Load environment variables from .env
load_dotenv()
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
if not OMDB_API_KEY:
    raise ValueError("OMDb API key not found. Please set OMDB_API_KEY in .env")


def user_input():
    """
    Display the menu and prompt the user for a choice.

    Returns:
        int: User's selected menu option (0-12)
    """
    print(f"\n{CYAN}********** My Movies Database **********{RESET}\n")
    print(f"{CYAN}Menu:{RESET}")
    print(f"{CYAN}0. Exit{RESET}")
    print(f"{CYAN}1. List movies{RESET}")
    print(f"{CYAN}2. Add movie{RESET}")
    print(f"{CYAN}3. Delete movie{RESET}")
    print(f"{CYAN}4. Update movie{RESET}")
    print(f"{CYAN}5. Stats{RESET}")
    print(f"{CYAN}6. Random movie{RESET}")
    print(f"{CYAN}7. Search movie{RESET}")
    print(f"{CYAN}8. Movies sorted by rating{RESET}")
    print(f"{CYAN}9. Movies sorted by year{RESET}")
    print(f"{CYAN}10. Filter movies{RESET}")
    print(f"{CYAN}11. Create Rating Histogram{RESET}")
    print(f"{CYAN}12. Generate Website{RESET}")

    while True:
        try:
            choice = input(f"{YELLOW}Enter choice (0-12): {RESET}").strip()
            if not choice:
                print(f"{RED}Input cannot be empty.{RESET}")
                continue
            choice = int(choice)
            if 0 <= choice <= 12:
                return choice
            print(f"{RED}Invalid choice. Enter a number from 0 to 12.{RESET}")
        except ValueError:
            print(f"{RED}Invalid input. Please enter a number.{RESET}")


def exit_program():
    """Exit the program gracefully."""
    print(f"{GREEN}Bye!{RESET}")


def return_movie_list():
    """List all movies in the database."""
    movies = movie_storage.get_movies()
    count = len(movies)
    print(f"{GREEN}{count} movies in total{RESET}")
    if count == 0:
        print(f"{RED}No movies to display.{RESET}")
        return
    for title, val in movies.items():
        print(f"{title} ({val['year']}): {val['rating']:.1f}")


def add_movie():
    """
    Add a movie using the OMDb API.

    Prompts user for a movie title and fetches data from the OMDb API.
    Saves title, year, rating, and poster URL to the database.
    """
    while True:
        title_input = input(
            f"{YELLOW}Enter movie title to add (or 'q' to quit): {RESET}"
        ).strip()
        if title_input.lower() in ("q", "quit", "exit"):
            print(f"{YELLOW}Add movie cancelled.{RESET}")
            return
        if not title_input:
            print(f"{RED}Movie title cannot be empty.{RESET}")
            continue

        params = {"t": title_input, "apikey": OMDB_API_KEY}
        try:
            response = requests.get(OMDB_URL, params=params, timeout=5)
            response.raise_for_status()
        except requests.RequestException:
            print(f"{RED}Error: Unable to connect to OMDb API.{RESET}")
            return

        data = response.json()
        if data.get("Response") == "False":
            print(f"{RED}Movie '{title_input}' not found on OMDb.{RESET}")
            continue

        title = data.get("Title")
        year_str = data.get("Year", "0")
        rating_str = data.get("imdbRating", "0")
        poster = data.get("Poster", "")

        try:
            year = int(year_str)
        except ValueError:
            print(f"{RED}Invalid year from API. Skipping movie.{RESET}")
            continue

        try:
            rating = float(rating_str) if rating_str != "N/A" else 0.0
        except ValueError:
            rating = 0.0

        movie_storage.add_movie(title, year, rating, poster)
        print(
            f"{GREEN}Movie '{title}' added: Year={year}, Rating={rating}, "
            f"Poster={poster}{RESET}"
        )
        return


def update_movie():
    """
    Update the rating of an existing movie.

    Prompts the user for a movie title and new rating.
    """
    movies = movie_storage.get_movies()
    while True:
        update_name_input = input(
            f"{YELLOW}Enter movie name to update (or 'q' to quit): {RESET}"
        ).strip()
        if update_name_input.lower() in ("q", "quit", "exit"):
            print(f"{YELLOW}Update cancelled.{RESET}")
            return
        if not update_name_input:
            print(f"{RED}Movie title cannot be empty.{RESET}")
            continue

        matched_key = next(
            (movie for movie in movies if movie.lower() == update_name_input.lower()),
            None,
        )
        if not matched_key:
            print(f"{RED}Movie '{update_name_input}' doesn't exist!{RESET}")
            continue

        while True:
            update_rating_input = input(
                f"{YELLOW}Enter new movie rating (0-10): {RESET}"
            ).strip()
            if update_rating_input.lower() in ("q", "quit", "exit"):
                print(f"{YELLOW}Update cancelled.{RESET}")
                return
            try:
                rating = float(update_rating_input)
                if 0 <= rating <= 10:
                    break
                print(f"{RED}Rating should be 0-10.{RESET}")
            except ValueError:
                print(f"{RED}Rating must be a number.{RESET}")

        movie_storage.update_movie(matched_key, rating)
        print(
            f"{GREEN}Movie '{matched_key}' rating updated to {rating:.1f}.{RESET}"
        )
        return


def delete_movie():
    """Delete a movie from the database."""
    movies = movie_storage.get_movies()
    while True:
        delete_name_input = input(
            f"{YELLOW}Enter movie name to delete (or 'q' to quit): {RESET}"
        ).strip()
        if delete_name_input.lower() in ("q", "quit", "exit"):
            print(f"{YELLOW}Delete cancelled.{RESET}")
            return
        if not delete_name_input:
            print(f"{RED}Movie title cannot be empty.{RESET}")
            continue

        matched_key = next(
            (movie for movie in movies if movie.lower() == delete_name_input.lower()),
            None,
        )
        if not matched_key:
            print(f"{RED}Movie '{delete_name_input}' doesn't exist!{RESET}")
            continue

        confirm = input(
            f"{YELLOW}Are you sure you want to delete '{matched_key}'? (y/n): {RESET}"
        ).strip().lower()
        if confirm == "y":
            movie_storage.delete_movie(matched_key)
            print(f"{GREEN}Movie '{matched_key}' successfully deleted.{RESET}")
        else:
            print(f"{YELLOW}Delete cancelled.{RESET}")
        return


def stats_movie():
    """Display stats: count, average, median, highest & lowest rating."""
    movies = movie_storage.get_movies()
    if not movies:
        print(f"{RED}No movies to show stats.{RESET}")
        return

    ratings = [m["rating"] for m in movies.values()]
    rating_avg = sum(ratings) / len(ratings)
    ratings_sorted = sorted(ratings)
    n = len(ratings_sorted)
    median = (ratings_sorted[n // 2] if n % 2 == 1
              else (ratings_sorted[n//2 - 1] + ratings_sorted[n//2]) / 2)
    highest_rating = max(movies.values(), key=lambda m: m["rating"])
    lowest_rating = min(movies.values(), key=lambda m: m["rating"])
    highest_movies = [t for t, v in movies.items() if v["rating"] == highest_rating["rating"]]
    lowest_movies = [t for t, v in movies.items() if v["rating"] == lowest_rating["rating"]]

    print(f"{GREEN}Total movies: {len(movies)}{RESET}")
    print(f"{GREEN}Average rating: {rating_avg:.1f}{RESET}")
    print(f"{GREEN}Median rating: {median:.1f}{RESET}")
    print(f"{GREEN}Highest rating: {highest_rating['rating']:.1f} - "
          f"{', '.join(highest_movies)}{RESET}")
    print(f"{GREEN}Lowest rating: {lowest_rating['rating']:.1f} - "
          f"{', '.join(lowest_movies)}{RESET}")


def random_movie():
    """Select a random movie from the database."""
    movies = movie_storage.get_movies()
    if not movies:
        print(f"{RED}No movies in the database.{RESET}")
        return
    title = random.choice(list(movies.keys()))
    movie = movies[title]
    print(f"{GREEN}Random movie:{RESET} {title} ({movie['year']}): {movie['rating']:.1f}")


def search_movie():
    """Search for a movie (exact, substring, fuzzy matches)."""
    movies = movie_storage.get_movies()
    if not movies:
        print(f"{RED}No movies to search.{RESET}")
        return
    search_input = input(f"{YELLOW}Enter movie name to search: {RESET}").strip()
    if not search_input:
        print(f"{RED}Search term cannot be empty.{RESET}")
        return

    found_any = False
    # Exact matches
    exact_matches = [t for t in movies if t.lower() == search_input.lower()]
    if exact_matches:
        print(f"{GREEN}Exact match found:{RESET}")
        for t in exact_matches:
            m = movies[t]
            print(f"{t} ({m['year']}): {m['rating']:.1f}")
        found_any = True

    # Substring matches
    substr_matches = [t for t in movies if search_input.lower() in t.lower()]
    substr_matches = [t for t in substr_matches if t not in exact_matches]
    if substr_matches:
        print(f"\n{GREEN}Titles containing '{search_input}':{RESET}")
        for t in substr_matches:
            m = movies[t]
            print(f"{t} ({m['year']}): {m['rating']:.1f}")
        found_any = True

    # Fuzzy matches
    lowered_titles = {t.lower(): t for t in movies}
    close_matches_lower = difflib.get_close_matches(
        search_input.lower(), lowered_titles.keys(), n=5, cutoff=0.4
    )
    close_matches = [lowered_titles[m] for m in close_matches_lower
                     if lowered_titles[m] not in exact_matches + substr_matches]
    if close_matches:
        print(f"\n{GREEN}Similar titles:{RESET}")
        for t in close_matches:
            m = movies[t]
            print(f"{t} ({m['year']}): {m['rating']:.1f}")
        found_any = True

    if not found_any:
        print(f"{RED}No matching movies found for '{search_input}'.{RESET}")


def movies_sorted_by_rating():
    """Display movies sorted by rating descending."""
    movies = movie_storage.get_movies()
    if not movies:
        print(f"{RED}No movies in the database.{RESET}")
        return
    sorted_movies = sorted(movies.items(), key=lambda x: x[1]["rating"], reverse=True)
    print(f"{GREEN}Movies sorted by rating:{RESET}")
    for title, val in sorted_movies:
        print(f"{title} ({val['year']}): {val['rating']:.1f}")


def movies_sorted_by_year():
    """Display movies sorted by year descending."""
    movies = movie_storage.get_movies()
    if not movies:
        print(f"{RED}No movies in the database.{RESET}")
        return
    sorted_movies = sorted(movies.items(), key=lambda x: x[1]["year"], reverse=True)
    print(f"{GREEN}Movies sorted by year:{RESET}")
    for title, val in sorted_movies:
        print(f"{title} ({val['year']}): {val['rating']:.1f}")


def filter_movies():
    """Filter movies by min rating and/or year range."""
    movies = movie_storage.get_movies()
    if not movies:
        print(f"{RED}No movies to filter.{RESET}")
        return
    print(f"{YELLOW}Enter filter criteria. Leave blank to skip.{RESET}")

    # Min rating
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

    # Start year
    while True:
        start_year_input = input(f"{YELLOW}Start year (4 digits): {RESET}").strip()
        if not start_year_input:
            start_year = None
            break
        if start_year_input.isdigit() and len(start_year_input) == 4:
            start_year = int(start_year_input)
            break
        print(f"{RED}Invalid year.{RESET}")

    # End year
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


def movie_histogram(filename):
    """Generate histogram of movie ratings."""
    import matplotlib.pyplot as plt

    movies = movie_storage.get_movies()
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


def generate_website():
    """Generate index.html website from template and movie database."""
    template_file = "_static/index_template.html"
    output_file = "index.html"
    css_path = "_static/style.css"  # Correct path for stylesheet

    try:
        with open(template_file, "r", encoding="utf-8") as f:
            template = f.read()
    except FileNotFoundError:
        print(f"{RED}Template '{template_file}' not found.{RESET}")
        return

    # Replace the CSS link dynamically
    template = template.replace(
        '<link rel="stylesheet" href="style.css"/>',
        f'<link rel="stylesheet" href="{css_path}"/>'
    )

    movies = movie_storage.get_movies()
    if not movies:
        movie_grid = "<p>No movies available</p>"
    else:
        items = []
        for title, val in movies.items():
            poster = val.get("poster", "")
            year = val.get("year", "")
            movie_html = (
                f'<li class="movie">'
                f'<img class="movie-poster" src="{poster}" alt="{title} Poster"/>'
                f'<div class="movie-title">{title}</div>'
                f'<div class="movie-year">{year}</div>'
                f"</li>"
            )
            items.append(movie_html)
        movie_grid = "\n".join(items)

    website_html = template.replace("__TEMPLATE_TITLE__", "My Movie App")
    website_html = website_html.replace("__TEMPLATE_MOVIE_GRID__", movie_grid)

    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(website_html)
        print(f"{GREEN}Website was generated successfully.{RESET}")
    except Exception as e:
        print(f"{RED}Error writing '{output_file}': {e}{RESET}")


def main():
    def create_histogram_handler():
        """Prompt user for filename and create histogram."""
        while True:
            filename = input(f"{YELLOW}Filename to save histogram (without .png), "
                            f"or 'q' to cancel: {RESET}").strip()
            if filename.lower() in ('q', 'quit', 'exit'):
                print(f"{YELLOW}Histogram creation cancelled.{RESET}")
                break
            if not filename:
                print(f"{RED}Filename cannot be empty.{RESET}")
                continue
            movie_histogram(filename)
            break

    """Main CLI loop."""
    dispatcher = {
        0: exit_program,
        1: return_movie_list,
        2: add_movie,
        3: delete_movie,
        4: update_movie,
        5: stats_movie,
        6: random_movie,
        7: search_movie,
        8: movies_sorted_by_rating,
        9: movies_sorted_by_year,
        10: filter_movies,
        11: create_histogram_handler,
        12: generate_website,
    }

    while True:
        choice = user_input()
        if choice == 0:
            dispatcher[choice]()
            break
        else:
            func = dispatcher.get(choice)
            if func:
                func()
            else:
                print(f"{RED}Invalid choice. Please try again.{RESET}")


if __name__ == "__main__":
    main()
