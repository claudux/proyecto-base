"""Comprueba que decisiones, limitaciones y riesgos coinciden con el README."""

import re
from pathlib import Path

from riesgos import RIESGOS


def filas(texto, prefijo):
    return [
        [campo.strip() for campo in linea.strip("|").split("|")]
        for linea in texto.splitlines()
        if re.match(rf"^\| {prefijo}-\d+ \|", linea)
    ]


def verificar(readme, decisiones, limitaciones):
    registros = filas(decisiones, "D")
    limites = filas(limitaciones, "LIM")
    ids = {fila[0] for fila in registros}
    ids_limite = {fila[0] for fila in limites}
    riesgos = {riesgo["id"] for riesgo in RIESGOS}
    decisiones_ok = len(ids) == len(registros) >= 5 and all(
        len(fila) == 6 and all(fila) and fila[1] in {"Vigente", "Reemplazada"} for fila in registros
    )
    limites_ok = bool(limites) and len(ids_limite) == len(limites) and all(
        len(fila) == 6 and all(fila) for fila in limites
    )
    origenes = set(re.findall(r"\(([^)]+\.md)\)", limitaciones))
    return (
        (decisiones_ok, "decisiones completas e identificadores únicos"),
        (decisiones_ok and all(fila[4] != fila[3] and fila[5] != fila[3] for fila in registros),
         "alternativas y costos diferenciados"),
        ("(docs/decisiones.md)" in readme and all(id_ in readme for id_ in ids), "decisiones enlazadas desde el README"),
        (limites_ok, "limitaciones completas e identificadores únicos"),
        (limites_ok and all(fila[3] in riesgos for fila in limites), "riesgos existentes"),
        ("(docs/limitaciones.md)" in readme and all(id_ in readme for id_ in ids_limite),
         "limitaciones enlazadas desde el README"),
        (bool(origenes) and all((Path("docs") / ruta).is_file() for ruta in origenes)
         and {"H-04", "H-05"} <= set(re.findall(r"H-\d+", limitaciones)), "orígenes y sondas límite trazables"),
    )


def main():
    documentos = ("README.md", "docs/decisiones.md", "docs/limitaciones.md")
    reglas = verificar(*(Path(ruta).read_text(encoding="utf-8") for ruta in documentos))
    for numero, (ok, detalle) in enumerate(reglas, 1):
        print(f"{'PASA' if ok else 'FALLA'} DEC-{numero} {detalle}")
    print(f"{sum(ok for ok, _ in reglas)} de {len(reglas)} comprobaciones cumplidas")
    return all(ok for ok, _ in reglas)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
