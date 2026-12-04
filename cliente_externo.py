"""Ejecuta la tabla de casos por HTTP real contra un servidor local."""

import sys

import httpx2

from casos import CASOS, ejecutar_caso


def ejecutar(base_url="http://127.0.0.1:8000"):
    try:
        with httpx2.Client(base_url=base_url, timeout=10) as cliente:
            salud = cliente.get("/salud")
            salud.raise_for_status()
            if salud.json()["modo"] != "local":
                print("Los casos reproducibles requieren SERVICIO_MODO=local.")
                return False
            cumplidos = 0
            for caso in CASOS:
                pasa, estado, _ = ejecutar_caso(cliente, caso)
                print(f"{'PASA' if pasa else 'FALLA'} {caso['id']} {caso['metodo']} {caso['ruta']} esperado={caso['estado']} obtenido={estado}")
                cumplidos += pasa
            print(f"{cumplidos} de {len(CASOS)} casos cumplidos")
            return cumplidos == len(CASOS)
    except httpx2.RequestError:
        print(f"No se pudo conectar con {base_url}; inicia uvicorn antes de ejecutar los casos.")
        return False


if __name__ == "__main__":
    if not ejecutar(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"):
        raise SystemExit(1)
