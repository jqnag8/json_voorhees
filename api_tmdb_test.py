import os
from enum import Enum
import requests

API_KEY: str | None = os.environ.get("TMDB_API_KEY", None)


search_movie_url: str = "https://api.themoviedb.org/3/search/movie"  

movie_title: str = input("Ingrese el nombre de la pelicula: ")

params: dict = {"query": movie_title, "page": 1, "language": "en-US"}
headers: dict = {"accept": "application/json", "Authorization": f"Bearer {API_KEY}"}

response = requests.get(search_movie_url, headers=headers, params=params)
response_json = requests.get(search_movie_url, headers=headers, params=params).json()

list_id_results: list[int] = []

for film in response_json["results"]:
    list_id_results.append(film["id"])

dict_results: dict = {}

for id_film in list_id_results:
    response = requests.get(
        f"https://api.themoviedb.org/3/movie/{id_film}?append_to_response=credits&language=en-US",
        headers=headers,
    ).json()

    nombre = response['original_title']
    director: set = set()

    for person in response['credits']['crew']: # Cambiar variable
        if person['job'] == 'Director':
            director.add(person['name'])

    dict_results[id_film] = (nombre, director)

    director = ', '.join(director)
    print(f"{list_id_results.index(id_film)}. {nombre} - {director}")

select_film = int(input("Seleccione una pelicula ingresando la posicion: "))
film_selected = dict_results[list_id_results[select_film]]

print(f"{film_selected[0]} - {', '.join(film_selected[1])}")



#

# Para ver los resultados completos

# results = response["results"]

# # Los resultados se encuentran en la prime clave 'results'

# for res in results:
#     print(res["title"])
#

# credits = response['credits']
# # print(response.keys())

