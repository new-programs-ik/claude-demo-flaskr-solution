# Claude Demo: Flaskr (solved version)

One possible solution to the debugging lab: both bugs fixed and both features built. All tests pass.

Each task is one commit, so you can read the changes task by task with `git log -p` or in the Commits tab on GitHub. The lab itself is at https://github.com/new-programs-ik/claude-demo-flaskr.

Flaskr is a small blog built with Python and Flask. People can register, log in, write posts, edit or delete their own posts, like posts, and comment on them. The home page is paginated. In this version **both bugs are fixed and both features are built**.

The app is about 550 lines of Python in six files, with a test suite next to it, so you can skim all of it in a few minutes.

## What the app does

| Page | URL | Who can use it |
|---|---|---|
| All posts, newest first, five per page (`/?page=2`) | `/` | Everyone |
| One post with its comments | `/<id>` | Everyone |
| Register | `/auth/register` | Everyone |
| Log in / Log out | `/auth/login`, `/auth/logout` | Everyone |
| Write a new post | `/create` | Logged-in users |
| Edit or delete a post | `/<id>/update` | The post's author only |
| Like or unlike a post | `/<id>/like` | Logged-in users |
| Comment on a post | `/<id>/comment` | Logged-in users |

## How it is built

```
Browser
   â”‚
   â–¼
flaskr/__init__.py     creates the app and plugs in the parts below
   â”‚
   â”œâ”€â”€ auth.py         register, log in, log out, "must be logged in" check
   â”œâ”€â”€ blog.py         the views: list, detail, create, update, delete, like, comment
   â”œâ”€â”€ posts.py        the SQL that reads posts, with comment and like counts
   â”œâ”€â”€ pagination.py   works out pages, offsets and prev/next
   â””â”€â”€ db.py           opens the SQLite database, init-db and seed-db commands
          â”‚
          â–¼
   schema.sql          six tables: user, post, comment, post_like, tag and post_tag
   instance/flaskr.sqlite   the database file (created on your machine)

templates/             HTML pages (Jinja), one folder per part: auth/ and blog/
static/style.css       styling
tests/                 pytest tests, plus test data in data.sql
```

A request flows like this: the browser asks for a URL, the matching function in `auth.py` or `blog.py` reads or writes the database through `db.py`, and returns an HTML page built from `templates/`.

## Set up on your machine

You need **Python 3.10 or newer** and **Git**.

**1. Get the code**
```
git clone https://github.com/new-programs-ik/claude-demo-flaskr-solution.git
cd claude-demo-flaskr-solution
```

**2. Create and activate a virtual environment**

macOS / Linux:
```
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):
```
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

**3. Install the app and the test tools**
```
pip install -e ".[test]"
```

**4. Create the database and add demo data**
```
flask --app flaskr init-db
flask --app flaskr seed-db
```
`seed-db` adds two demo users, `alice` (password `alice123`) and `bob` (password `bob123`), thirteen posts, and a few comments and likes. You can also register your own users in the app.

**5. Run the app**
```
flask --app flaskr run --debug
```
Open http://127.0.0.1:5000 in your browser. Stop the server with Ctrl+C.

**6. Run the tests**
```
pytest
```
All 85 tests pass in this version.

To start again with a clean database, run `flask --app flaskr init-db` and then `flask --app flaskr seed-db`.

## What was changed

Each task is one commit. Open the commit to see exactly what changed.

| Task | What was wrong or missing | The change |
|---|---|---|
| Bug 1: the pages | The page count rounded down, in two places, and the offset used a fixed page size of 4 instead of 5 | `flaskr/pagination.py`: round up with `math.ceil`, and use the page's own size |
| Bug 2: the numbers | Joining comments and likes in one query multiplied the rows, so the counts were too high | `flaskr/posts.py`: count distinct comments and likes |
| Feature 1: search | Readers could not find old posts | Search by title, body and author on the home page. Values go in as SQL parameters, `%` and `_` are plain characters, and the search stays in the page links |
| Feature 2: tags | Writers could not label posts | Tags on create and edit, tag links on the list and post pages, and `/?tag=python` to filter, together with search and pages |

Run one task's tests at a time:

| Task | Run this |
|---|---|
| Bug 1 | `pytest tests/test_bug1_pagination.py` |
| Bug 2 | `pytest tests/test_bug2_counts.py` |
| Feature 1 | `pytest tests/test_feature1_search.py` |
| Feature 2 | `pytest tests/test_feature2_tags.py` |

This is one possible solution. Your own version can look different, as long as the tests pass.

## Troubleshooting

- **`flask` is not recognised:** the virtual environment is not active. Run the activate command from step 2 again.
- **Windows says running scripts is disabled:** run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once in PowerShell, or use Command Prompt and run `.venv\Scripts\activate.bat`.
- **Port 5000 is busy:** run `flask --app flaskr run --debug --port 5001` and open http://127.0.0.1:5001.
- **`no such table` error:** run `flask --app flaskr init-db`, and then `flask --app flaskr seed-db` to add the demo data back.

## Credits

Based on the Flaskr tutorial app from the Flask project (https://github.com/pallets/flask/tree/main/examples/tutorial), used under the BSD 3-Clause licence in [LICENSE.txt](LICENSE.txt).
