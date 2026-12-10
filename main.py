import json
import os
import secrets
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.encoders import jsonable_encoder
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from schemas import Movie

# --- Etapa 4: seguridad ---------------------------------------------------
# Usuario y clave de HTTP Basic (en la entrega real, usar variables de entorno).
USUARIO = os.environ.get("API_USER", "admin")
CLAVE = os.environ.get("API_PASS", "1234")

seguridad = HTTPBasic()


def verificar(credenciales: HTTPBasicCredentials = Depends(seguridad)) -> str:
    """Autenticacion Basic: se exige en POST y DELETE."""
    usuario_ok = secrets.compare_digest(credenciales.username, USUARIO)
    clave_ok = secrets.compare_digest(credenciales.password, CLAVE)
    if not (usuario_ok and clave_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o clave incorrectos",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credenciales.username


# Limite de solicitudes por segundo, por IP, para todos los endpoints.
limiter = Limiter(key_func=get_remote_address, default_limits=["10/second"])

json_vorhees = FastAPI()
json_vorhees.state.limiter = limiter
json_vorhees.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
json_vorhees.add_middleware(SlowAPIMiddleware)
# ---------------------------------------------------------------------------


@json_vorhees.get("/movie")
def show_films(title: Annotated[str | None, Query(max_length=50)] = None):
    with open("servidor.json", "r") as f:
        db = json.load(f)
    if title:
        return [m for m in db if title.lower() in m["title"].lower()]
    return db


@json_vorhees.post("/movie", dependencies=[Depends(verificar)])
def add_film(movie: Movie):
    with open("servidor.json", "r") as f:
        db = json.load(f)
        db.append(jsonable_encoder(movie))

    with open("servidor.json", "w") as f_1:
        json.dump(db, f_1)

    return {"message": 'Pelicula agregada correctamente'}


@json_vorhees.delete("/movie", dependencies=[Depends(verificar)])
def delete_film(title: Annotated[str, Query(max_length=50)]):
    with open("servidor.json", "r") as f:
        db = json.load(f)

    updated_db = [m for m in db if m["title"].lower() != title.lower()]

    if len(updated_db) == len(db):
        raise HTTPException(status_code=404, detail="Película no encontrada")

    with open("servidor.json", "w") as f_1:
        json.dump(updated_db, f_1)

    return {"message": f"'{title}' eliminada correctamente"}
