"""Lee requerimientos, criterios e hitos de la ficha de U3.1."""

from pathlib import Path
import re

from verificar_ficha import RUTA, leer_requerimientos, leer_secciones


def numero(valor):
    return float(valor.replace(",", "."))


def cargar(ruta=RUTA):
    texto = Path(ruta).read_text(encoding="utf-8")
    secciones = leer_secciones(texto)
    rf, rnf, cajones = leer_requerimientos(secciones[2][1])
    criterios = []
    for cid, cubre, contenido in re.findall(
        r"(?m)^- (CA-\d{2}) \(((?:RF|RNF)-\d{2})\): (.+)$", secciones[4][1]
    ):
        criterios.append({"id": cid, "cubre": cubre, "texto": contenido})
    hitos = []
    patron_hito = (
        r"(?m)^- (H\d+) \((\d+(?:[.,]\d+)?) h\): (.+?)\. "
        r"Cubre: (.+?)\. Se comprueba con: (.+?)\.$"
    )
    for hid, horas, descripcion, cubre, pruebas in re.findall(patron_hito, secciones[5][1]):
        hitos.append({
            "id": hid,
            "horas": numero(horas),
            "descripcion": descripcion,
            "cubre": re.findall(r"(?:RF|RNF)-\d{2}", cubre),
            "criterios": re.findall(r"CA-\d{2}", pruebas),
        })
    disponibles = re.search(r"(?m)^Horas disponibles: (\d+(?:[.,]\d+)?) h$", secciones[5][1])
    margen = re.search(r"(?m)^Margen de imprevistos: (\d+(?:[.,]\d+)?) h$", secciones[5][1])
    return {
        "secciones": secciones,
        "rf": rf,
        "rnf": rnf,
        "cajones": cajones,
        "criterios": criterios,
        "hitos": hitos,
        "disponibles": numero(disponibles.group(1)) if disponibles else None,
        "margen": numero(margen.group(1)) if margen else None,
    }
