# 🎬 My Movie App
<img width="1321" height="436" alt="Screenshot 2025-10-03 at 23 53 33" src="https://github.com/user-attachments/assets/643be494-5a26-4596-bd95-f03b94cfc247" />


A command-line and web-based movie database application using SQLite and the OMDb API.
Manage your movie collection, generate statistics, create rating histograms, 
and even generate a fully functional static website!

---
## 🌟 Features

| Feature             | Description                                                  |
| ------------------- | ------------------------------------------------------------ |
| List Movies         | Display all movies in the database.                          |
| Add Movies          | Add movies using the OMDb API (title, year, rating, poster). |
| Delete Movies       | Remove unwanted movies from the database.                    |
| Update Ratings      | Update ratings for existing movies.                          |
| Statistics          | View average, median, highest, and lowest ratings.           |
| Random Movie        | Pick a random movie from your collection.                    |
| Search              | Exact, substring, and fuzzy matching for movie titles.       |
| Sorting & Filtering | Sort by rating or year, filter by rating/year range.         |
| Rating Histogram    | Generate histogram chart of movie ratings.                   |
| Website Generation  | Create a static `index.html` website with movie grid.        |


---

## 🗂 Project Structure

```bash
.
├── LICENSE
├── _static/                 # HTML template and CSS for website
│   ├── index_template.html
│   └── style.css
├── data/                    # SQLite database
│   └── movies.db
├── index.html               # Generated website
├── main.py                  # CLI entry point
├── requirements.txt         # Python dependencies
└── storage/                 # Database operations
    └── movie_storage_sql.py
```
### Application Flow:
```bash

          ┌──────────────┐
          │   main.py    │
          │  (CLI Menu)  │
          └──────┬───────┘
                 │ User selects option
     ┌───────────┴───────────┐
     │                       │
     ▼                       ▼
Add/Update/Delete          Display/Stats
     │                       │
     └──────────┬────────────┘
                │
                ▼
         ┌──────────────┐
         │ storage/     │
         │ movie_storage│
         │ _sql.py      │
         └──────┬───────┘
                │ Executes CRUD
                ▼
         ┌──────────────┐
         │  SQLite DB   │
         │ data/movies.db│
         └──────┬───────┘
                │ Fetch data
                ▼
     ┌─────────────────────┐
     │ Optional: Generate  │
     │ Website (index.html)│
     │ from _static template│
     └─────────────────────┘
                │
                ▼
        ┌─────────────┐
        │ index.html  │
        │ + _static/  │
        │ CSS/Template│
        └─────────────┘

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
```bash
********** My Movies Database **********

Menu:
0. Exit
1. List movies
2. Add movie
...
12. Generate Website

```
### CLI Screenshot:
<img width="592" height="302" alt="Screenshot 2025-10-03 at 23 50 58" src="https://github.com/user-attachments/assets/fb67a9ff-7d1a-4d9c-aa3b-03182eb54a21" />

### Website Screenshot:
<img width="1321" height="436" alt="Screenshot 2025-10-03 at 23 53 33" src="https://github.com/user-attachments/assets/f321b085-e6bb-4a55-bd92-69ceed87308c" />

### ➕ Adding a Movie
```bash
- Choose Option 2: Add Movie
- Enter movie title.
- Movie details are fetched from OMDb API and saved to the database.
- Example output:
  
  Movie 'Inception' added: Year=2010, Rating=8.8, Poster=https://...
```
## 🌐 Generating Website

Choose Option 12: Generate Website
A static index.html is created in the root folder.
The website includes:
- Movie poster
- Movie title
- Release year
- Generated Website Layout:
```bash
+-------------------+
| My Movie App      |
+-------------------+
| Poster | Title    |
|        | Year     |
+-------------------+
```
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
```

### ✨ Acknowledgments
Masterschool
- For the Codio project.
OMDb API
- for the free movies data API


## 🙋‍♂️ Author
**Abhisakh Sarma**
GitHub: [https://github.com/abhisakh](https://github.com/abhisakh)
_Contributions and feedback are always welcome!_
