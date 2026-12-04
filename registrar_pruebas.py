"""Registra la misma tabla ejecutada dentro de FastAPI y por HTTP real."""

import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio.logica import modo_consulta
from servicio.main import app

RUTA = Path("docs/registro_pruebas.md")


def verificar_cobertura(casos):
    validos = [caso for caso in casos if caso["id"].startswith("V-")]
    invalidos = [caso for caso in casos if caso["id"].startswith("I-")]
    errores = []
    if len(validos) < 4:
        errores.append("se piden al menos cuatro casos válidos, uno por ruta")
    if len(invalidos) < 5:
        errores.append("se piden al menos cinco casos inválidos")
    for estado in (404, 405, 422):
        if not any(caso["estado"] == estado for caso in invalidos):
            errores.append(f"falta un caso inválido con estado {estado}")
    if not any("sin_evidencia" in caso["contiene"] for caso in validos):
        errores.append("falta un caso válido sin evidencia")
    rutas = {caso["ruta"].split("?")[0].split("/")[1] for caso in validos}
    if not {"salud", "consulta", "indicadores", "fuentes"} <= rutas:
        errores.append("faltan casos válidos para alguna de las cuatro rutas")
    return errores


def registrar(base_url="http://127.0.0.1:8000"):
    if modo_consulta() != "local":
        print("ERROR: el registro reproducible requiere SERVICIO_MODO=local")
        return False
    errores = verificar_cobertura(CASOS)
    if errores:
        for error in errores:
            print("ERROR:", error)
        return False
    try:
        with TestClient(app) as interno, httpx2.Client(base_url=base_url, timeout=10) as externo:
            salud = externo.get("/salud")
            salud.raise_for_status()
            if salud.json()["modo"] != "local":
                print("ERROR: el servidor externo debe usar SERVICIO_MODO=local")
                return False
            filas = []
            for caso in CASOS:
                pasa_interno, estado_interno, _ = ejecutar_caso(interno, caso)
                pasa_externo, estado_externo, _ = ejecutar_caso(externo, caso)
                filas.append((caso, pasa_interno, estado_interno, pasa_externo, estado_externo))
    except httpx2.RequestError:
        print(f"ERROR: no se pudo conectar con {base_url}; inicia uvicorn")
        return False
    cumplidos = sum(dentro and fuera for _, dentro, _, fuera, _ in filas)
    lineas = [
        "# Registro de pruebas de la API",
        "",
        f"Fecha UTC: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}",
        "Modo: local, con catálogo y corpus ficticios; sin Gemini ni clave de API.",
        f"Servidor externo: `{base_url}`",
        f"Resultado: {cumplidos} de {len(filas)} casos cumplidos dentro y fuera.",
        "",
        "| Caso | Descripción | Esperado | Dentro | HTTP real | Resultado |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for caso, dentro, estado_dentro, fuera, estado_fuera in filas:
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} | {caso['estado']} | "
            f"{estado_dentro} | {estado_fuera} | {'PASA' if dentro and fuera else 'FALLA'} |"
        )
    lineas += [
        "",
        "Los casos están definidos en `casos.py` y se ejecutaron con `tests/test_servicio.py`, "
        "`cliente_externo.py` y este registrador. Un 200 con `sin_evidencia` significa "
        "que la petición es válida pero las fuentes ficticias no permiten responder.",
        "Este registro comprueba el contrato HTTP en modo local; la calidad de las "
        "respuestas generadas por Gemini se evaluará por separado.",
        "",
    ]
    RUTA.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Registro escrito en {RUTA}: {cumplidos} de {len(filas)} casos")
    return cumplidos == len(filas)


if __name__ == "__main__":
    if not registrar(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"):
        raise SystemExit(1)
