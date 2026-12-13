"""Valida el conjunto, la bitácora y dos recorridos actuales por la interfaz."""

import re
from pathlib import Path

import httpx2

from ejecutar_escenarios import DESTINOS, cumplidos, correr
from escenarios import ESCENARIOS


def bitacora():
    texto = Path("docs/bitacora_ajustes.md").read_text(encoding="utf-8")
    filas = [linea.strip("|").split("|") for linea in texto.splitlines() if re.match(r"^\| \d+ \|", linea)]
    conservadas = []
    for fila in filas:
        fila = [celda.strip() for celda in fila]
        if len(fila) != 7 or not all(fila) or fila[-1] not in {"conservar", "descartar"}:
            return False, None
        cifras = [re.fullmatch(r"(\d+) de (\d+)", celda) for celda in fila[4:6]]
        if not all(cifras):
            return False, None
        antes, despues = [tuple(map(int, cifra.groups())) for cifra in cifras]
        if antes[1] != despues[1] or any(pasan > total or total == 0 for pasan, total in (antes, despues)):
            return False, None
        if fila[-1] == "conservar":
            conservadas.append((antes, despues))
    valida = len(filas) >= 2 and any(despues[0] > antes[0] for antes, despues in conservadas)
    return valida, conservadas[-1][1] if conservadas else None


def servicios_responden():
    try:
        with httpx2.Client(timeout=5, trust_env=False) as cliente:
            for nombre, base in DESTINOS.items():
                respuesta = cliente.get(base + "/salud").raise_for_status().json()
                if respuesta.get("estado") != "operativo":
                    return False
                if nombre == "api" and respuesta.get("modo") != "local":
                    return False
    except (httpx2.HTTPError, ValueError):
        return False
    return True


def verificar():
    ids = {e.id for e in ESCENARIOS}
    categorias = {e.categoria for e in ESCENARIOS}
    escenarios_ok = len(ids) == len(ESCENARIOS) >= 10 and len(categorias) >= 4 and {
        "fuera de alcance", "error esperado", "control"
    } <= categorias
    bitacora_ok, esperado = bitacora()
    salud = servicios_responden()
    resultados = {}
    segundos = 0.0
    completa = repetible = False
    if salud:
        resultados, segundos = correr()
        segunda, _ = correr()
        completa = all(not motivos for motivos in resultados.values())
        repetible = resultados == segunda and esperado == (cumplidos(resultados), len(resultados))
    reglas = (escenarios_ok, bitacora_ok, salud, completa, repetible)
    detalles = ("estructura de escenarios", "bitácora de ajustes", "interfaz y API en modo local",
                f"{cumplidos(resultados)} de {len(resultados)} escenarios por la interfaz",
                "dos corridas iguales y coherentes con la bitácora")
    for numero, (ok, detalle) in enumerate(zip(reglas, detalles), 1):
        print(f"{'PASA' if ok else 'FALLA'} EJE-{numero} {detalle}")
    print(f"{sum(reglas)} de 5 comprobaciones cumplidas")
    return all(reglas), resultados, segundos


if __name__ == "__main__":
    raise SystemExit(0 if verificar()[0] else 1)
