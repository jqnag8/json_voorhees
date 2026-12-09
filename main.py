import json
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.encoders import jsonable_encoder

import functions
from schemas import Movie

json_vorhees = FastAPI()


@json_vorhees.get("/")
def show_films():
    with open("servidor.json", "r") as f:
        db = json.load(f)

        return db


@json_vorhees.post("/movie")
def add_film(movie: Movie):
    with open('servidor.json', "w") as f:
        json.dump(jsonable_encoder(movie), f, indent=2, ensure_ascii=False)


@json_vorhees.get('/movie/add')
def select_film_and_add(movie_name: Annotated[str, Query(max_length=50)]):
    ids_list: list[int] = functions.search_movie(movie_name)

    pass

    
