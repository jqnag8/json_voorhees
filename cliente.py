import getpass

import requests

SERVER = "http://127.0.0.1:8000"   # Etapa 5: cambiar por la IP del servidor

_credenciales = None   # (usuario, clave): se piden la primera vez que hacen falta


def credenciales() -> tuple[str, str]:
    """Etapa 4: pide usuario y clave (HTTP Basic) una sola vez, para POST y DELETE."""
    global _credenciales
    if _credenciales is None:
        usuario = input("Usuario: ").strip()
        clave = getpass.getpass("Clave: ")   # no se ve lo que se escribe
        _credenciales = (usuario, clave)
    return _credenciales


def olvidar_credenciales() -> None:
    """Si el servidor las rechaza (401), se vuelven a pedir en el proximo intento."""
    global _credenciales
    _credenciales = None


def mostrar_error(error: requests.HTTPError) -> None:
    respuesta = error.response
    try:
        detalle = respuesta.json().get("detail")
    except ValueError:
        detalle = respuesta.text
    print(f"Error {respuesta.status_code}: {detalle}")


def listar(titulo: str | None = None) -> list[dict]:
    """GET /movie (con ?title=... filtra por titulo)."""
    params = {"title": titulo} if titulo else None
    r = requests.get(f"{SERVER}/movie", params=params, timeout=10)
    r.raise_for_status()
    return r.json()


def agregar(movie_id: int, titulo: str, directores: list[str], fecha: str) -> dict:
    """POST /movie con el cuerpo que define schemas.Movie del servidor."""
    cuerpo = {
        "movie_id": movie_id,
        "title": titulo,
        "director": directores,
        "release_date": fecha,
    }
    r = requests.post(f"{SERVER}/movie", json=cuerpo, auth=credenciales(), timeout=10)
    r.raise_for_status()
    return r.json()


def borrar(titulo: str) -> dict:
    """DELETE /movie?title=... borra por titulo."""
    r = requests.delete(f"{SERVER}/movie", params={"title": titulo}, auth=credenciales(), timeout=10)
    r.raise_for_status()
    return r.json()


def linea(p: dict) -> str:
    # Las peliculas del archivo usan "id" y "directors"; las agregadas por POST
    # usan "movie_id" y "director" (nombres del schema del servidor).
    movie_id = p.get("id", p.get("movie_id"))
    directores = ", ".join(p.get("directors") or p.get("director") or []) or "Desconocido"
    return (f"[{movie_id}] {p['title']} - {directores} - {p['release_date']} "
            f"| visto: {p.get('watched')} | puntaje TMDB: {p.get('vote_average')}")


def main() -> None:
    while True:
        print("\n1. Listar todas  2. Buscar por titulo")
        print("3. Agregar pelicula  4. Borrar por titulo  0. Salir")
        opcion = input("Opcion: ").strip()
        try:
            if opcion == "1":
                for p in listar():
                    print(linea(p))
            elif opcion == "2":
                encontradas = listar(input("Titulo (o parte): ").strip())
                if not encontradas:
                    print("No hay coincidencias.")
                for p in encontradas:
                    print(linea(p))
            elif opcion == "3":
                movie_id = int(input("ID de TMDB: "))
                titulo = input("Titulo: ").strip()
                directores = [d.strip() for d in input("Directores (separados por coma): ").split(",") if d.strip()]
                fecha = input("Fecha de estreno (AAAA-MM-DD): ").strip()
                print("Agregada:", agregar(movie_id, titulo, directores, fecha))
            elif opcion == "4":
                print(borrar(input("Titulo exacto: ").strip()))
            elif opcion == "0":
                break
            else:
                print("Opcion invalida.")
        except ValueError:
            print("Dato invalido: revise lo que ingreso.")
        except requests.HTTPError as error:
            if error.response.status_code == 401:
                olvidar_credenciales()
                print("Usuario o clave incorrectos.")
            mostrar_error(error)
        except requests.RequestException as error:
            print("No se pudo conectar con el servidor:", error)


if __name__ == "__main__":
    main()
