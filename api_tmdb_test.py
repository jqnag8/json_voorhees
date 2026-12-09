import os
import requests

# Configuración
API_KEY: str | None = os.environ.get("TMDB_API_KEY")
BASE_URL = "https://api.themoviedb.org/3"


def get_headers() -> dict[str, str]:
    if not API_KEY:
        raise RuntimeError("Falta configurar la variable de entorno TMDB_API_KEY.")
    return {
        "accept": "application/json",
        "Authorization": f"Bearer {API_KEY}",
    }


def search_movie(movie_title: str, limit: int = 5) -> list[int]:
    """Busca películas por título y devuelve una lista con sus IDs de TMDB."""
    url = f"{BASE_URL}/search/movie"
    params = {"query": movie_title, "page": 1, "language": "en-US"}

    response = requests.get(url, headers=get_headers(), params=params, timeout=10)
    response.raise_for_status()
    results = response.json().get("results", [])

    return [film["id"] for film in results[:limit]]


def film_details(film_id: int) -> dict:
    """Obtiene los detalles de una película en formato diccionario listo para JSON."""
    url = f"{BASE_URL}/movie/{film_id}"
    params = {"append_to_response": "credits", "language": "en-US"}

    response = requests.get(url, headers=get_headers(), params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    crew = data.get("credits", {}).get("crew", [])
    directors = sorted(
        {person["name"] for person in crew if person.get("job") == "Director"}
    )

    return {
        "id": data["id"],
        "title": data.get("original_title", ""),
        "release_date": data.get("release_date", ""),
        "directors": directors,
    }


def main() -> None:
    movie_name = input("Ingrese el nombre de la película: ").strip()
    if not movie_name:
        print("Debe ingresar un nombre válido.")
        return

    id_list = search_movie(movie_name)
    if not id_list:
        print("No se encontraron resultados.")
        return

    films: list[dict] = [film_details(film_id) for film_id in id_list]

    print("\nResultados encontrados:")
    for pos, film in enumerate(films, start=1):
        directors_str = ", ".join(film["directors"]) or "Desconocido"
        print(
            f"{pos}. [ID: {film['id']}] {film['title']} - Dir: {directors_str} - {film['release_date']}"
        )

    try:
        select_pos = int(input("\nSeleccione una película ingresando la posición: "))
        if select_pos < 1 or select_pos > len(films):
            raise IndexError
        film_selected = films[select_pos - 1]
    except (ValueError, IndexError):
        print("Posición inválida.")
        return

    directors_str = ", ".join(film_selected["directors"]) or "Desconocido"
    print(f"\nSeleccionada: {film_selected['title']} - {directors_str} - {film_selected['release_date']}")


if __name__ == "__main__":
    main()
