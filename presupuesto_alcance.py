"""Presupuesto de U3.1 para el MVP académico ficticio."""

HORAS_DISPONIBLES = 20
RESERVA_PRUEBAS_DOCS = 0.30
MARGEN_IMPREVISTOS = 0.20
FACTOR_NOVEDAD = 1.5

# Las horas base de tecnologías nuevas se multiplican por FACTOR_NOVEDAD.
FUNCIONALIDADES = [
    ("H1", "FastAPI y contrato JSON", 2, True, "imprescindible", False),
    ("H2", "Variación con datos ficticios", 2, False, "imprescindible", False),
    ("H3", "Documentos y abstención", 2, False, "imprescindible", False),
    ("H4", "Docker y arranque reproducible", 2, True, "imprescindible", False),
    ("RF-05", "Memoria por sesión en servicio", 2, False, "deseable", False),
    ("RF-06", "Fuentes institucionales reales", 6, True, "fuera", True),
    ("RF-07", "Interfaz web", 6, True, "fuera", False),
]


def horas_estimadas(item):
    return item[2] * (FACTOR_NOVEDAD if item[3] else 1)


def calcular():
    reserva = HORAS_DISPONIBLES * RESERVA_PRUEBAS_DOCS
    margen = HORAS_DISPONIBLES * MARGEN_IMPREVISTOS
    construccion = HORAS_DISPONIBLES - reserva - margen
    elegidas = [item for item in FUNCIONALIDADES if item[4] == "imprescindible"]
    total = sum(horas_estimadas(item) for item in elegidas)
    errores = []
    if any(item[5] for item in elegidas):
        errores.append("Un imprescindible requiere sistemas reales")
    if total > construccion:
        errores.append("Los imprescindibles exceden el presupuesto de construcción")
    return reserva, margen, construccion, total, errores


if __name__ == "__main__":
    reserva, margen, construccion, total, errores = calcular()
    print(f"Horas disponibles: {HORAS_DISPONIBLES:g} h")
    print(f"Reserva para pruebas, documentación y defensa: {reserva:g} h")
    print(f"Margen de imprevistos: {margen:g} h")
    print(f"Presupuesto de construcción: {construccion:g} h")
    for item in FUNCIONALIDADES:
        print(f"{item[0]} | {item[4]} | {horas_estimadas(item):g} h | {item[1]}")
    print(f"Imprescindibles: {total:g} h de {construccion:g} h")
    for error in errores:
        print("ERROR:", error)
    if errores:
        raise SystemExit(1)
