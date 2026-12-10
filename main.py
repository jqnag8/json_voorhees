import json
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.encoders import jsonable_encoder

from schemas import Movie

json_vorhees = FastAPI()


@json_vorhees.get("/movie")
def show_films(title: Annotated[str | None, Query(max_length=50)] = None):
    with open("servidor.json", "r") as f:
        db = json.load(f)
    if title:
        return [m for m in db if title.lower() in m["title"].lower()]
    return db


@json_vorhees.post("/movie")
def add_film(movie: Movie):
    with open("servidor.json", "r") as f:
        db = json.load(f)
        db.append(jsonable_encoder(movie))

    with open("servidor.json", "w") as f_1:
        json.dump(db, f_1)

    return {"message": 'Pelicula agregada correctamente'}


@json_vorhees.delete("/movie")
def delete_film(title: Annotated[str, Query(max_length=50)]):
    with open("servidor.json", "r") as f:
        db = json.load(f)

    updated_db = [m for m in db if m["title"].lower() != title.lower()]

    if len(updated_db) == len(db):
        raise HTTPException(status_code=404, detail="Película no encontrada")

    with open("servidor.json", "w") as f_1:
        json.dump(updated_db, f_1)

    return {"message": f"'{title}' eliminada correctamente"}
