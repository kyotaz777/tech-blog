from app.database import get_connection


def get_articles():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, title
                FROM articles
                ORDER BY created_at DESC, id DESC
                """
            )
            rows = cur.fetchall()

    articles = []

    for row in rows:
        articles.append({
            "id": row[0],
            "title": row[1] 
        })

    return articles


def get_article(article_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, title, content, is_published
                FROM articles
                WHERE id = %s
                """,
                (article_id,),
            )
            row = cur.fetchone()

    if row is None:
        return None

    return {
        "id": row[0],
        "title": row[1],
        "content": row[2],
        "is_published": row[3],
    }

def create_article(title: str, content: str, is_published: bool):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO articles (title, content, is_published)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (title, content, is_published),
            )

            row = cur.fetchone()

    return row[0]

def update_article(
    article_id: int,
    title: str,
    content: str,
    is_published: bool,
):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE articles
                SET
                    title = %s,
                    content = %s,
                    is_published = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING id, title, content, is_published, updated_at
                """,
                (title, content, is_published, article_id),
            )

            row = cur.fetchone()

    if row is None:
        return None

    return {
        "id": row[0],
        "title": row[1],
        "content": row[2],
        "is_published": row[3],
        "updated_at": row[4],
    }

def delete_article(article_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM articles
                WHERE id = %s
                RETURNING id
                """,
                (article_id,),
            )

            row = cur.fetchone()

    if row is None:
        return None

    return row[0]