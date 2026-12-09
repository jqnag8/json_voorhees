from pydantic import BaseModel, Field


class Movie(BaseModel):
    movie_id: int
    title: str = Field(gt=0, max_length=50)
    director: list[str]
    release_date: str



    
