from pydantic import BaseModel, Field


class Movie(BaseModel):
    id: int
    title: str = Field(min_length=1, max_length=50)
    directors: list[str]
    release_date: str



    
