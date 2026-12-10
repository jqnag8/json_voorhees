<<<<<<< HEAD
import os
import requests
import functions

# Configuración de conexión al servidor (cambiar IP en Etapa 5)
SERVER_IP = os.environ.get("SERVER_IP", "127.0.0.1")
SERVER_PORT = os.environ.get("SERVER_PORT", "8000")
SERVER_URL = f"http://{SERVER_IP}:{SERVER_PORT}"

# Credenciales para HTTP Basic Auth (Etapa 4)
API_USER = os.environ.get("API_USER", "admin")
API_PASS = os.environ.get("API_PASS", "1234")
AUTH = (API_USER, API_PASS)


def print_movies(movies: list[dict]) -> None:
    if not movies:
        print("\nNo hay películas para mostrar.")
        return

    print(f"\nPelículas encontradas ({len(movies)}):")
    for pos, film in enumerate(movies, start=1):
        directors = ", ".join(film.get("directors", [])) or "Desconocido"
        print(
            f"{pos}. [ID: {film['id']}] {film['title']} "
            f"({film['release_date']}) - Dir: {directors}"
        )


def list_all_movies() -> None:
    response = requests.get(f"{SERVER_URL}/movie", timeout=10)
    response.raise_for_status()
    print_movies(response.json())


def search_in_server() -> None:
    title = input("Ingrese el título (o parte) a buscar en el servidor: ").strip()
    if not title:
        print("Debe ingresar un texto válido.")
        return

    response = requests.get(
        f"{SERVER_URL}/movie",
        params={"title": title},
        timeout=10,
    )
    response.raise_for_status()
    print_movies(response.json())


def add_movie_from_tmdb() -> None:
    movie_name = input("Ingrese el nombre de la película a buscar en TMDB: ").strip()
    if not movie_name:
        print("Debe ingresar un nombre válido.")
        return

    id_list = functions.search_movie(movie_name)
    if not id_list:
        print("No se encontraron resultados en TMDB.")
        return

    films: list[dict] = [functions.film_details(film_id) for film_id in id_list]
    print_movies(films)

    try:
        select_pos = int(input("\nSeleccione la posición de la película a guardar: "))
        if select_pos < 1 or select_pos > len(films):
            raise IndexError
        film_selected = films[select_pos - 1]
    except (ValueError, IndexError):
        print("Posición inválida.")
        return

    response = requests.post(
        f"{SERVER_URL}/movie",
        json=film_selected,
        auth=AUTH,
        timeout=10,
    )

    if response.status_code == 201:
        print(f"\n[201 Created] '{film_selected['title']}' agregada al servidor.")
    elif response.status_code == 401:
        print("\n[401 Unauthorized] Credenciales incorrectas.")
    elif response.status_code == 429:
        print("\n[429 Too Many Requests] Límite de solicitudes por segundo excedido.")
    else:
        print(f"\nError [{response.status_code}]: {response.text}")


def update_movie() -> None:
    title = input("Ingrese el título exacto de la película a modificar: ").strip()
    if not title:
        print("Debe ingresar un título válido.")
        return

    # Primero obtenemos los datos actuales para conservar el ID y campos sin cambios
    res_get = requests.get(f"{SERVER_URL}/movie", params={"title": title}, timeout=10)
    res_get.raise_for_status()
    matches = [m for m in res_get.json() if m["title"].lower() == title.lower()]

    if not matches:
        print("No se encontró ninguna película con ese título exacto.")
        return

    current = matches[0]
    print(f"\nEditando: {current['title']} ({current['release_date']})")
    print("(Dejá vacío y presioná Enter para mantener el valor actual)\n")

    new_title = input(f"Nuevo título [{current['title']}]: ").strip() or current["title"]
    new_date = (
        input(f"Nueva fecha YYYY-MM-DD [{current['release_date']}]: ").strip()
        or current["release_date"]
    )
    directors_input = input(
        f"Nuevos directores separados por coma [{', '.join(current['directors'])}]: "
    ).strip()
    new_directors = (
        [d.strip() for d in directors_input.split(",") if d.strip()]
        if directors_input
        else current["directors"]
    )

    updated_payload = {
        "id": current["id"],
        "title": new_title,
        "release_date": new_date,
        "directors": new_directors,
    }

    response = requests.put(
        f"{SERVER_URL}/movie",
        params={"title": title},
        json=updated_payload,
        auth=AUTH,
        timeout=10,
    )

    if response.status_code == 200:
        print(f"\n[200 OK] '{new_title}' actualizada correctamente.")
    elif response.status_code == 401:
        print("\n[401 Unauthorized] Credenciales incorrectas.")
    else:
        print(f"\nError [{response.status_code}]: {response.text}")


def delete_movie() -> None:
    title = input("Ingrese el título exacto de la película a eliminar: ").strip()
    if not title:
        print("Debe ingresar un título válido.")
        return

    response = requests.delete(
        f"{SERVER_URL}/movie",
        params={"title": title},
        auth=AUTH,
        timeout=10,
    )

    if response.status_code == 200:
        print(f"\n[200 OK] {response.json().get('message')}")
    elif response.status_code == 404:
        print("\n[404 Not Found] Película no encontrada en el servidor.")
    elif response.status_code == 401:
        print("\n[401 Unauthorized] Credenciales incorrectas.")
    else:
        print(f"\nError [{response.status_code}]: {response.text}")


def test_security_and_rate_limit() -> None:
    """Ejecuta pruebas automáticas de Etapa 4 (401 sin auth y 429 rate limit)."""
    print("\n--- Prueba 1: DELETE sin credenciales (esperado: 401) ---")
    r_unauth = requests.delete(
        f"{SERVER_URL}/movie",
        params={"title": "Friday the 13th"},
        timeout=10,
    )
    print(f"Respuesta del servidor: {r_unauth.status_code} - {r_unauth.json()}")

    print("\n--- Prueba 2: Ráfaga de 8 GET seguidos (esperado: 429) ---")
    for i in range(1, 9):
        r_burst = requests.get(f"{SERVER_URL}/movie", timeout=10)
        print(f"Petición {i}: HTTP {r_burst.status_code}")


def main() -> None:
    print(f"=== Cliente json-voorhees conectado a {SERVER_URL} ===")

    menu = """
Seleccione una opción:
1. Listar todas las películas guardadas (GET)
2. Buscar película en el servidor por título (GET)
3. Buscar película en TMDB y guardar en el servidor (POST)
4. Modificar una película existente (PUT)
5. Eliminar una película del servidor (DELETE)
6. Probar seguridad Basic Auth y Rate Limit (Etapa 4)
0. Salir
Opción: """

    while True:
        option = input(menu).strip()
        try:
            if option == "1":
                list_all_movies()
            elif option == "2":
                search_in_server()
            elif option == "3":
                add_movie_from_tmdb()
            elif option == "4":
                update_movie()
            elif option == "5":
                delete_movie()
            elif option == "6":
                test_security_and_rate_limit()
            elif option == "0":
                print("Saliendo...")
                break
            else:
                print("Opción no válida.")
        except requests.exceptions.ConnectionError:
            print(f"\n[Error de red] No se pudo conectar con el servidor en {SERVER_URL}.")
        except requests.exceptions.Timeout:
            print("\n[Timeout] El servidor tardó demasiado en responder.")
        except requests.exceptions.RequestException as err:
            print(f"\n[Error HTTP] {err}")


if __name__ == "__main__":
    main()
