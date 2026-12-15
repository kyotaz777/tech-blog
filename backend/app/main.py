import os

import psycopg
from fastapi import FastAPI, HTTPException,status
from pydantic import BaseModel, Field

class ArticleCreate(BaseModel):
    title: str = Field(min_length=1,max_length=255)
    content: str = Field(min_length=1)
    is_published: bool = False

class ArticleUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    is_published: bool

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI!"}


@app.get("/db-check")
def check_database():

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5,
    ) as conn:

        with conn.cursor() as cur:

            cur.execute("SELECT current_database()")

            database_name = cur.fetchone()[0]

    return {
        "status": "ok",
        "database": database_name,
    }

@app.post("/articles", status_code=status.HTTP_201_CREATED)
def create_article(article: ArticleCreate):

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    ) as conn:

        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO articles (title, content, is_published)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (
                    article.title,
                    article.content,
                    article.is_published,
                ),
            )

            article_id = cur.fetchone()[0]

    return {
        "id": article_id,
        "message": "Article created successfully",
    }


@app.get("/articles")
def get_articles():

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    ) as conn:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id, title, content, is_published
                FROM articles
                ORDER BY created_at DESC, id DESC
                """
            )

            rows = cur.fetchall()

    articles = []

    for row in rows:
        articles.append({
            "id": row[0],
            "title": row[1],
            "content": row[2],
            "is_published": row[3],
        })

    return articles

@app.get("/articles/{article_id}")
def get_article(article_id: int):

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    ) as conn:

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
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return {
        "id": row[0],
        "title": row[1],
        "content": row[2],
        "is_published": row[3],
    }

@app.put("/articles/{article_id}")
def update_article(article_id: int, article: ArticleUpdate):

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    ) as conn:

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
                (
                    article.title,
                    article.content,
                    article.is_published,
                    article_id,
                ),
            )

            row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return {
        "id": row[0],
        "title": row[1],
        "content": row[2],
        "is_published": row[3],
        "updated_at": row[4],
    }

@app.delete("/articles/{article_id}")
def delete_article(article_id: int):

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    ) as conn:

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
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return {
        "id": row[0],
        "message": "Article deleted successfully",
    }