"""Ejecuta los escenarios por HTTP y compara dos corridas si se solicita."""

import argparse
from time import perf_counter

import httpx2

from escenarios import ESCENARIOS

DESTINOS = {"interfaz": "http://127.0.0.1:8080", "api": "http://127.0.0.1:8000"}


def evaluar(caso, respuesta):
    if respuesta.status_code != caso.http:
        return (f"HTTP {respuesta.status_code}, esperado {caso.http}",)
    datos = respuesta.json()
    if not isinstance(datos, dict):
        return ("se esperaba un objeto JSON",)
    if caso.http == 422:
        # FastAPI valida la longitud en la interfaz y la API valida los espacios.
        errores = datos.get("detail", [])
        invalida = datos.get("codigo") == "entrada_invalida" or (
            isinstance(errores, list)
            and any(isinstance(error, dict) and error.get("loc", [])[-1:] == ["pregunta"] for error in errores)
        )
        return () if invalida else ("error de validación sin identificar",)
    motivos = []
    esperado = "respondida" if caso.fuentes else "sin_evidencia"
    if datos.get("estado") != esperado or datos.get("modo") != "local":
        motivos.append(f"se esperaba {esperado} en modo local")
    if datos.get("fuentes") != list(caso.fuentes):
        motivos.append("fuentes distintas a las esperadas")
    texto = datos.get("respuesta")
    if not isinstance(texto, str) or any(parte not in texto for parte in caso.contiene):
        motivos.append("contenido esperado ausente")
    return tuple(motivos)


def correr(destino="interfaz"):
    resultados = {}
    inicio = perf_counter()
    with httpx2.Client(base_url=DESTINOS[destino], timeout=10, trust_env=False) as cliente:
        for caso in ESCENARIOS:
            try:
                respuesta = cliente.post("/consulta", json={"pregunta": caso.pregunta, "session_id": caso.id})
                resultados[caso.id] = evaluar(caso, respuesta)
            except (httpx2.HTTPError, ValueError) as error:
                resultados[caso.id] = (f"respuesta no evaluable ({type(error).__name__})",)
    return resultados, perf_counter() - inicio


def cumplidos(resultados):
    return sum(not motivos for motivos in resultados.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", choices=DESTINOS, default="interfaz")
    parser.add_argument("--dos-veces", action="store_true")
    args = parser.parse_args()
    primera, segundos = correr(args.destino)
    for id_, motivos in primera.items():
        print(f"FALLA {id_}: {', '.join(motivos)}" if motivos else f"PASA  {id_}")
    print(f"{cumplidos(primera)} de {len(primera)} escenarios cumplidos en {segundos:.2f} s")
    iguales = True
    if args.dos_veces:
        segunda, segundos = correr(args.destino)
        iguales = primera == segunda
        print(f"Segunda corrida: {cumplidos(segunda)} de {len(segunda)} en {segundos:.2f} s. Resultados iguales: {iguales}")
    return iguales and all(not motivos for motivos in primera.values())


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
