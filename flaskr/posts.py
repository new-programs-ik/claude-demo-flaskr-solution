"""Read-side queries for posts. The views in blog.py call these."""

POST_COLUMNS = (
    "p.id, p.title, p.body, p.created, p.author_id, u.username,"
    " (SELECT COUNT(*) FROM comment c WHERE c.post_id = p.id) AS comment_count,"
    " (SELECT COUNT(*) FROM post_like l WHERE l.post_id = p.id) AS like_count"
)


def _escape(term):
    return term.replace("!", "!!").replace("%", "!%").replace("_", "!_")


def _filters(q, tag):
    where, args = [], []
    if q:
        like = f"%{_escape(q.lower())}%"
        where.append(
            "(lower(p.title) LIKE ? ESCAPE '!' OR lower(p.body) LIKE ? ESCAPE '!'"
            " OR lower(u.username) LIKE ? ESCAPE '!')"
        )
        args += [like, like, like]
    if tag:
        where.append(
            "p.id IN (SELECT pt.post_id FROM post_tag pt JOIN tag t ON t.id = pt.tag_id"
            " WHERE t.name = ?)"
        )
        args.append(tag.lower())
    return (" WHERE " + " AND ".join(where)) if where else "", args


def count_posts(db, q=None, tag=None):
    where, args = _filters(q, tag)
    return db.execute(
        "SELECT COUNT(*) FROM post p JOIN user u ON p.author_id = u.id" + where, args
    ).fetchone()[0]


def list_posts(db, limit, offset, q=None, tag=None):
    """Posts for one page, newest first, with their comment and like counts."""
    where, args = _filters(q, tag)
    return db.execute(
        "SELECT p.id, p.title, p.body, p.created, p.author_id, u.username,"
        " COUNT(DISTINCT c.id) AS comment_count, COUNT(DISTINCT l.user_id) AS like_count"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " LEFT JOIN comment c ON c.post_id = p.id"
        " LEFT JOIN post_like l ON l.post_id = p.id"
        + where
        + " GROUP BY p.id"
        " ORDER BY p.created DESC, p.id DESC"
        " LIMIT ? OFFSET ?",
        args + [limit, offset],
    ).fetchall()


def parse_tags(raw):
    """'Python, python,  Flask ,' -> ['python', 'flask'] (max 5, no duplicates)."""
    seen = []
    for part in (raw or "").split(","):
        name = part.strip().lower()
        if name and name not in seen:
            seen.append(name)
    return seen[:5]


def set_tags(db, post_id, names):
    db.execute("DELETE FROM post_tag WHERE post_id = ?", (post_id,))
    for name in names:
        db.execute("INSERT OR IGNORE INTO tag (name) VALUES (?)", (name,))
        tag_id = db.execute("SELECT id FROM tag WHERE name = ?", (name,)).fetchone()[0]
        db.execute("INSERT INTO post_tag (post_id, tag_id) VALUES (?, ?)", (post_id, tag_id))


def tags_for(db, post_ids):
    """{post_id: [tag names]} for the given posts, in one query."""
    if not post_ids:
        return {}
    marks = ",".join("?" * len(post_ids))
    rows = db.execute(
        "SELECT pt.post_id, t.name FROM post_tag pt JOIN tag t ON t.id = pt.tag_id"
        f" WHERE pt.post_id IN ({marks}) ORDER BY t.name",
        list(post_ids),
    ).fetchall()
    out = {}
    for r in rows:
        out.setdefault(r["post_id"], []).append(r["name"])
    return out


def get_post_row(db, id):
    """One post with its author and counts, or None."""
    return db.execute(
        f"SELECT {POST_COLUMNS}"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE p.id = ?",
        (id,),
    ).fetchone()


def list_comments(db, post_id):
    return db.execute(
        "SELECT c.id, c.body, c.created, c.author_id, u.username"
        " FROM comment c JOIN user u ON c.author_id = u.id"
        " WHERE c.post_id = ? ORDER BY c.created, c.id",
        (post_id,),
    ).fetchall()
