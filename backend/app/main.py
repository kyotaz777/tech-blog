from fastapi import FastAPI, HTTPException,status
from app.database import get_connection
from app.schemas import (
    ArticleCreate,
    ArticleUpdate,
    ArticleListResponse,
    ArticleDetailResponse,
)
from app.repositories import articles as article_repository

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI!"}


@app.get("/db-check")
def check_database():

    with get_connection() as conn:

        with conn.cursor() as cur:

            cur.execute("SELECT current_database()")

            database_name = cur.fetchone()[0]

    return {
        "status": "ok",
        "database": database_name,
    }

@app.post("/articles", status_code=status.HTTP_201_CREATED)
def create_article(article: ArticleCreate):

    article_id = article_repository.create_article(
        title=article.title,
        content=article.content,
        is_published=article.is_published,
    )

    return {
        "id": article_id,
        "message": "Article created successfully",
    }


@app.get(
    "/articles",
    response_model=list[ArticleListResponse],
)
def get_articles():
    return article_repository.get_articles()

@app.get(
    "/articles/{article_id}",
    response_model=ArticleDetailResponse,
)
@app.get(
    "/articles/{article_id}",
    response_model=ArticleDetailResponse,
)
def get_article(article_id: int):

    article = article_repository.get_article(article_id)

    if article is None:
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return article



@app.put("/articles/{article_id}")
def update_article(article_id: int, article: ArticleUpdate):
    update_article = article_repository.update_article(
                    article_id,
                    article.title,
                    article.content,
                    article.is_published,
                )

    if update_article is None:
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return update_article

@app.delete("/articles/{article_id}")
def delete_article(article_id: int):
    delete_id = article_repository.delete_article(article_id)
    
    if delete_id is None:
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return {
        "id": delete_id,
        "message": "Article deleted successfully",
    }