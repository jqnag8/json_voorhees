# 🔪 json-voorhees — API REST Cliente-Servidor con TMDB

> *“He’s back… and this time he’s persisting data in local JSON.”*

Proyecto Final desarrollado para la asignatura **IA3.5 Redes de Datos** de la **Tecnicatura Universitaria en Inteligencia Artificial (TUIA)** — Facultad de Ciencias Exactas, Ingeniería y Agrimensura (FCEIA), Universidad Nacional de Rosario (UNR).

---

## 📋 Descripción del Proyecto

El objetivo del trabajo es implementar una arquitectura de comunicación **Cliente-Servidor** sobre HTTP utilizando Python. El sistema obtiene información de películas desde la API externa de **The Movie Database (TMDB)** y permite al cliente consultar, incorporar, modificar y eliminar registros almacenados de forma persistente en un archivo **JSON local** alojado en el servidor.

La aplicación contempla controles de seguridad mediante **autenticación HTTP Basic**, políticas de **limitación de tasa (Rate Limiting)** y despliegue distribuido entre **dos hosts distintos** dentro de una red.

---

## 👥 Integrantes

* **Integrante 1:** `<Nombre y Apellido>`
* **Integrante 2:** `<Nombre y Apellido>`

---

## 🛠️ Tecnologías Utilizadas

* **Lenguaje:** Python 3.10+
* **Servidor API:** FastAPI + Uvicorn
* **Cliente HTTP / Consumo TMDB:** `requests`
* **Seguridad y Rate Limiting:** `fastapi.security` (HTTP Basic) / `slowapi`
* **Formato de intercambio y persistencia:** JSON



