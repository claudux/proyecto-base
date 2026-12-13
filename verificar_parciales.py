"""Comprueba plan, contratos, aislamiento, pruebas y detección de defectos."""

import ast
import subprocess
import sys
from pathlib import Path

from verificar_defectos import DEFECTOS, ejecutar


def main():
    plan = Path("docs/pruebas_parciales.md").read_text(encoding="utf-8")
    filas = [linea.strip("| ").split("|") for linea in plan.splitlines() if linea.startswith("| ")]
    entradas = {fila[0].strip(): [valor.strip() for valor in fila] for fila in filas[2:]}
    archivos = [Path(f"tests/parciales/test_{nombre}.py") for nombre in DEFECTOS]
    completo = len(entradas) == len(filas) - 2 and set(entradas) == set(DEFECTOS) and all(
        len(fila) == 7 and all(fila) and Path(fila[4]) == archivo and archivo.is_file()
        for fila, archivo in zip((entradas[n] for n in DEFECTOS), archivos)
    )
    arboles = [ast.parse(archivo.read_text(encoding="utf-8")) for archivo in archivos] if completo else []
    pruebas = [[n.name for n in arbol.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
               for arbol in arboles]
    prohibidos = {"httpx", "httpx2", "requests", "socket", "subprocess", "os", "servicio.main", "fastapi.testclient"}
    aisladas = bool(arboles) and all(
        nombre.split(".")[0] not in prohibidos and nombre not in prohibidos
        for arbol in arboles for nodo in ast.walk(arbol)
        for nombre in ([a.name for a in nodo.names] if isinstance(nodo, ast.Import)
                       else [nodo.module or ""] if isinstance(nodo, ast.ImportFrom) else [])
    )
    pasa = completo and subprocess.run([sys.executable, "-m", "pytest", "-q", *map(str, archivos)]).returncode == 0
    defectos = pasa and all(ejecutar().values()) and all(fila[-1] == "sí" for fila in entradas.values())
    reglas = (completo, bool(pruebas) and all(len(p) >= 3 and any(n.startswith("test_contrato") for n in p) for p in pruebas),
              aisladas, pasa, defectos)
    for numero, ok in enumerate(reglas, 1):
        print(f"{'PASA' if ok else 'FALLA'} PAR-{numero}")
    print(f"{sum(reglas)} de 5 comprobaciones cumplidas")
    return all(reglas)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
