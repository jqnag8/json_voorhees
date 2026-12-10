from pydantic import BaseModel, Field


class Movie(BaseModel):
    movie_id: int
    title: str = Field(min_length=1, max_length=50)
    director: list[str]
    release_date: str



    
