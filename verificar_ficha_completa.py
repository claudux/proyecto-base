"""Comprueba cobertura, horas y revisión de la ficha completa."""

from pathlib import Path
import re

from ficha_datos import cargar
from verificar_ficha import RUTA, verificar

REVISION = Path("docs/revision_alcance.md")


def verificar_completa(ficha):
    errores = []
    secciones = ficha["secciones"]
    for numero in (4, 5):
        if "[PENDIENTE" in secciones[numero][1] or "[COMPLETAR" in secciones[numero][1]:
            errores.append(f"la sección {numero} conserva marcas pendientes")
    criterios = ficha["criterios"]
    if len(criterios) != len(re.findall(r"(?m)^- CA-", secciones[4][1])):
        errores.append("hay criterios que no siguen el formato CA-NN")
    ids_ca = [c["id"] for c in criterios]
    if len(ids_ca) != len(set(ids_ca)):
        errores.append("hay criterios CA duplicados")
    existentes = set(ficha["rf"]) | set(ficha["rnf"])
    cubiertos = set()
    for c in criterios:
        if c["cubre"] not in existentes:
            errores.append(f"{c['id']} referencia un requerimiento inexistente")
        cubiertos.add(c["cubre"])
    exigidos = set(ficha["cajones"]["Imprescindible"] or []) | set(ficha["rnf"])
    for rid in sorted(exigidos - cubiertos):
        errores.append(f"{rid} no tiene criterio de aceptación")
    hitos = ficha["hitos"]
    if len(hitos) != len(re.findall(r"(?m)^- H\d+", secciones[5][1])):
        errores.append("hay hitos que no siguen el formato HN")
    if not 3 <= len(hitos) <= 6:
        errores.append("se piden entre 3 y 6 hitos")
    if ficha["disponibles"] is None or ficha["margen"] is None:
        errores.append("faltan horas disponibles o margen")
    elif sum(h["horas"] for h in hitos) > ficha["disponibles"] - ficha["margen"]:
        errores.append("los hitos exceden las horas disponibles menos el margen")
    probados, requerimientos_en_hitos = set(), set()
    for h in hitos:
        if not h["cubre"] or not h["criterios"]:
            errores.append(f"{h['id']} no indica cobertura o criterios")
        for rid in h["cubre"]:
            if rid not in existentes:
                errores.append(f"{h['id']} referencia {rid} inexistente")
        for cid in h["criterios"]:
            if cid not in ids_ca:
                errores.append(f"{h['id']} referencia {cid} inexistente")
        requerimientos_en_hitos.update(h["cubre"])
        probados.update(h["criterios"])
    for rid in sorted(set(ficha["cajones"]["Imprescindible"] or []) - requerimientos_en_hitos):
        errores.append(f"{rid} imprescindible sin hito")
    for cid in sorted(set(ids_ca) - probados):
        errores.append(f"{cid} sin hito que lo compruebe")
    if not REVISION.is_file():
        errores.append(f"falta {REVISION}")
    else:
        texto = REVISION.read_text(encoding="utf-8")
        hallazgos = re.findall(r"(?m)^- Hallazgo \d+(?: \(criterio \d\))?: .+$", texto)
        decisiones = re.findall(r"(?m)^  Decisión: (?:aceptado|rechazado|aplazado)\b", texto)
        if len(hallazgos) < 2:
            errores.append("la revisión necesita al menos dos hallazgos")
        if len(hallazgos) != len(decisiones):
            errores.append("cada hallazgo necesita una línea Decisión: con dos espacios")
    return errores


if __name__ == "__main__":
    if not RUTA.is_file():
        raise SystemExit(f"No existe {RUTA}")
    errores, avisos = verificar(RUTA.read_text(encoding="utf-8"))
    if not errores:
        errores.extend(verificar_completa(cargar()))
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        raise SystemExit(1)
    print("Ficha verificada: las cinco secciones son coherentes")
    if "autorrevisión preliminar" in REVISION.read_text(encoding="utf-8"):
        print("AVISO: falta repetir la autorrevisión después de al menos un día")
