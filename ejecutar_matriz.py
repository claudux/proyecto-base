"""Ejecuta la matriz mediante el transporte ASGI en memoria."""

import hashlib
import json
from pathlib import Path

from fastapi.testclient import TestClient

from matriz_pruebas import MATRIZ
from servicio.main import app

FICHA = Path("docs/ficha_diseno_funcional.md")


def evaluar(caso, respuesta):
    *_, estado, campos, fragmentos = caso
    motivos = []
    if respuesta.status_code != estado:
        motivos.append(f"HTTP esperado {estado}, obtenido {respuesta.status_code}")
    try:
        datos = respuesta.json()
    except ValueError:
        datos = None
    if not isinstance(datos, dict) or any(datos.get(campo) != valor for campo, valor in campos.items()):
        motivos.append("contrato JSON distinto del esperado")
    contenido = datos.get("respuesta") if isinstance(datos, dict) and estado == 200 else respuesta.text
    if not isinstance(contenido, str) or any(fragmento not in contenido for fragmento in fragmentos):
        motivos.append("contenido esperado ausente")
    return motivos


def ejecutar(matriz=MATRIZ):
    resultados = {}
    with TestClient(app, raise_server_exceptions=False) as cliente:
        for caso in matriz:
            id_, _, _, metodo, ruta, entrada, *_ = caso
            respuesta = cliente.request(metodo, ruta, json=entrada)
            resultados[id_] = (respuesta.status_code, evaluar(caso, respuesta))
    return resultados


def huella(matriz=MATRIZ):
    return hashlib.sha256(json.dumps(matriz, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
