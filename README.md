# 🎬 My Movie App

<img width="1321" height="436" alt="Screenshot" src="https://github.com/user-attachments/assets/643be494-5a26-4596-bd95-f03b94cfc247" />

A command-line and web-based movie database app built with Python, SQLite, and the OMDb API.

> Manage your movie collection with per-user profiles, notes, country flags, visual stats, and static website generation!

---

## 🧠 Learn & Practice with My Movie App
This project is an excellent opportunity to level up your Python and full-stack fundamentals by combining APIs, 
databases, and data visualization — all in one real-world application.

You’ll not only build a powerful command-line movie manager but also learn to generate personalized static websites with real movie data from the OMDb API.

### 🎯 What You’ll Learn

- 🔗 API Integration (OMDb) — Learn to connect your Python app to external APIs, handle responses, and extract structured data.
- 🗃 SQLite & SQLAlchemy — Practice managing persistent movie data using efficient and clean database queries.
- 🧩 Modular Programming — Write scalable, reusable, and maintainable Python code by separating logic into multiple modules.
- 🎨 Data Visualization — Create bar charts and histograms with Matplotlib to visualize your movie ratings interactively.
- 🕹 CLI App Design — Build a user-friendly, menu-driven command-line interface with strong input validation and feedback.
- 🌐 Static Website Generation — Automatically generate a personalized HTML website with country flags, posters, and IMDb links.
- 🧼 Code Quality — Follow PEP 8 standards, use docstrings, and write clean, readable, and professional-grade Python code.

### 🚀 Why This Project Matters

By completing My Movie App, you’ll have hands-on experience with core backend development skills, including:
API communication, CRUD operations, user data persistence, and automation through Python.

It’s the perfect next step toward mastering data-driven apps — where code meets creativity, and logic meets design.

---
## 🌟 Features

| Feature             | Description                                                                 |
| ------------------ | --------------------------------------------------------------------------- |
| 👥 User Profiles    | Each user manages their own movie collection and preferences.              |
| 📥 Add Movies       | Add movies using the OMDb API. Automatically fetch year, poster, country. |
| ✏️ Update Movies    | Update ratings and personal notes per movie.                              |
| 🗑 Delete Movies    | Remove unwanted movies from your list.                                     |
| 📃 List Movies      | View all your saved movies.                                                |
| 📊 Stats            | View average, median, highest, and lowest movie ratings.                  |
| 🎲 Random Movie     | Pick a random movie to watch.                                              |
| 🔍 Search           | Find movies by exact, partial, or similar matches.                         |
| 🔃 Sort & Filter    | Sort by rating/year, filter by rating and year range.                     |
| 📈 Rating Histogram | Create a PNG histogram of your movie ratings.                             |
| 🌐 Website          | Generate a personalized static website with flag emojis, posters & links. |
| 🔄 Switch Users     | Switch between user profiles from within the app.                          |

---

## 🗂 Project Structure

```bash
.
├── LICENSE
├── .env                       # Contains your OMDb API key
├── _static/
│   ├── index_template.html    # Template used for HTML website
│   └── style.css              # Styling for the generated website
├── data/
│   └── movies.db              # SQLite database
├── index.html                 # Generated website file (per user)
├── main.py                    # CLI application
├── requirements.txt           # Python dependencies
└── storage/
    └── movie_storage_sql.py   # Database logic & OMDb integration

## 🧭 Application Flow:
```bash

          ┌──────────────┐
          │   main.py    │
          │  (CLI Menu)  │
          └──────┬───────┘
                 │
         User selects option
     ┌────────────┴────────────┐
     │                         │
     ▼                         ▼
Add/Update/Delete         View/Stats/Search
     │                         │
     └────────────┬────────────┘
                  ▼
          ┌──────────────┐
          │ movie_storage│
          │ _sql.py      │
          └──────┬───────┘
                 ▼
         ┌──────────────┐
         │ SQLite DB    │
         │ (movies.db)  │
         └──────┬───────┘
                ▼
     ┌─────────────────────┐
     │  Optional: Generate │
     │  Personalized HTML  │
     └─────────────────────┘


```

## ⚙️ Setup Instructions

#### 1. Clone the repository
```bash
git clone <your-repo-url>
cd <project-folder>

```
#### 2. Create and activate a virtual environment
```bash
python3 -m venv myproject-env
source myproject-env/bin/activate      # macOS/Linux
myproject-env\Scripts\activate         # Windows

```
#### 3. Install dependencies
```bash
pip install -r requirements.txt

```
#### 4. Create `.env ` file in project root:
```bash
OMDB_API_KEY=your_api_key_here

```
#### 5. Run the CLI application
```bash
python main.py

```
## 🖥 Using the Application
### Menu Example:

### CLI Screenshot:
<img width="562" height="536" alt="Screenshot 2025-10-05 at 00 33 47" src="https://github.com/user-attachments/assets/48f769f3-d03d-48b6-85af-c6f3b89e2db4" />

### Website Screenshot:
<img width="1562" height="876" alt="Screenshot 2025-10-05 at 00 16 02" src="https://github.com/user-attachments/assets/548fa16f-4d45-4554-8ebf-20c2b2f055f0" />


### ➕ Adding a Movie
```bash
- Choose Option 2: Add Movie
- Enter movie title.
- Movie details are fetched from OMDb API and saved to the database.
- Example output:
  
  Movie 'Inception' added: Year=2010, Rating=8.8, Poster=https://...
```
## 🌐 Generating Website

Choose Option 12: Generate Website.
This creates a personalized username.html in the root folder.

A static index.html is created in the root folder.
1. The website includes:
2. The page includes:
3. Movie Poster
4. Title with flag emoji 🎌
5. Year & IMDb rating ⭐
6. Clickable IMDb link
User's custom note (on hover)
- Generated Website Layout:(shown above)

## 📊 Rating Histogram

Generates a PNG chart of movie ratings.
Prompted for filename, saved in project root.

## 🛠 Dependencies
Listed in requirements.txt:
```bash
sqlalchemy
requests
python-dotenv
matplotlib
pycountry
```

### ✨ Acknowledgments
Masterschool
- For the Codio project.
OMDb API
- for the free movies data API


## 🙋‍♂️ Author
**Patrick Mashegwana**
GitHub: [https://github.com/patrickmashegwana](https://github.com/patrickmashegwana)

_Contributions and feedback are always welcome!_
