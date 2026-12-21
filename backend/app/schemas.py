from pydantic import BaseModel,Field

class ArticleCreate(BaseModel):
    title: str = Field(min_length=1,max_length=255)
    content: str = Field(min_length=1)
    is_published: bool = False

class ArticleUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    is_published: bool

class ArticleDetailResponse(BaseModel):
    id: int
    title: str
    content: str
    is_published: bool

class ArticleListResponse(BaseModel):
    id: int
    title: str