import os

import requests

# class APIKeyError(Exception):
#     pass


API_KEY: str | None = os.environ.get("TMDB_API_KEY", None)

# if not API_KEY: # API_KEY validation
#     raise APIKeyError("La API key no existe o no es válida")


search_movie_url = "https://api.themoviedb.org/3/search/movie"  # Como usar la url -> https://developer.themoviedb.org/reference/search-movie

movie_title = input("Ingrese el nombre de la pelicula: ")

params = {"query": movie_title}
headers = {"accept": "application/json", "Authorization": f"Bearer {API_KEY}"}

response = requests.get(
    search_movie_url, headers=headers, params=params
).json()  # el get retorna datos en formato json (ver header). Se usa .json() para que se decodifique

# print(response) # Para ver los resultados completos

results = response["results"]

# Los resultados se encuentran en la prime clave 'results'

for res in results:
    print(res["title"])
