"""Verifica las secciones 1 a 3 de la ficha de U3.1."""

from pathlib import Path
import re
import unicodedata

RUTA = Path("docs/ficha_diseno_funcional.md")
TITULOS = {
    1: "problema de negocio",
    2: "requerimientos y alcance",
    3: "arquitectura de la solucion",
    4: "criterios de aceptacion",
    5: "plan de construccion por hitos",
}


def normalizar(texto):
    nfd = unicodedata.normalize("NFD", texto)
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn").lower()


def leer_secciones(texto):
    secciones = {}
    for bloque in re.split(r"(?m)^## ", texto)[1:]:
        titulo, _, cuerpo = bloque.partition("\n")
        m = re.match(r"(\d)\.\s*(.*)", titulo)
        if m:
            secciones[int(m.group(1))] = (normalizar(m.group(2)), cuerpo.strip())
    return secciones


def leer_requerimientos(cuerpo):
    rf = dict(re.findall(r"(?m)^- (RF-\d{2}): (.+)$", cuerpo))
    rnf = dict(re.findall(r"(?m)^- (RNF-\d{2}): (.+)$", cuerpo))
    cajones = {}
    for nombre in ("Imprescindible", "Deseable", "Fuera de alcance"):
        m = re.search(rf"(?m)^{nombre}:\s*(.*)$", cuerpo)
        cajones[nombre] = re.findall(r"RF-\d{2}", m.group(1)) if m else None
    return rf, rnf, cajones


def verificar(texto):
    errores, avisos = [], []
    secciones = leer_secciones(texto)
    for numero, titulo in TITULOS.items():
        if numero not in secciones or titulo not in secciones[numero][0]:
            errores.append(f"falta la sección {numero} ({titulo})")
    if errores:
        return errores, avisos
    for numero in (1, 2, 3):
        if "[COMPLETAR" in secciones[numero][1]:
            errores.append(f"la sección {numero} conserva marcas [COMPLETAR]")
    problema = normalizar(secciones[1][1])
    for palabra in ("chatbot", "rag", "modelo", "llm", "inteligencia artificial"):
        if re.search(rf"\b{palabra}\b", problema):
            avisos.append(f"el problema menciona la solución: {palabra}")
    if "estimacion" not in problema:
        avisos.append("el problema no declara una estimación")
    rf, rnf, cajones = leer_requerimientos(secciones[2][1])
    if len(rf) < 3:
        errores.append("se piden al menos 3 RF")
    if len(rnf) < 2:
        errores.append("se piden al menos 2 RNF")
    for rid, contenido in rnf.items():
        if not re.search(r"\d", contenido):
            errores.append(f"{rid} no tiene cifra verificable")
    for nombre, ids in cajones.items():
        if ids is None:
            errores.append(f"falta la línea {nombre}:")
    if not errores:
        if not cajones["Imprescindible"] or len(cajones["Imprescindible"]) > 5:
            errores.append("el MVP debe tener entre 1 y 5 RF imprescindibles")
        clasificados = sum(cajones.values(), [])
        for rid in rf:
            if clasificados.count(rid) != 1:
                errores.append(f"{rid} debe aparecer en un solo cajón")
        for rid in clasificados:
            if rid not in rf:
                errores.append(f"{rid} no está definido")
    rutas = re.findall(r"docs/[\w./-]+\.(?:png|jpg|jpeg)", secciones[3][1])
    if not rutas:
        errores.append("la arquitectura no referencia un diagrama")
    for ruta in rutas:
        if not Path(ruta).is_file():
            errores.append(f"no existe el diagrama {ruta}")
    return errores, avisos


if __name__ == "__main__":
    if not RUTA.is_file():
        raise SystemExit(f"No existe {RUTA}; ejecutar desde la raíz del repositorio")
    errores, avisos = verificar(RUTA.read_text(encoding="utf-8"))
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        raise SystemExit(1)
    print("Ficha verificada: secciones 1 a 3 completas")
