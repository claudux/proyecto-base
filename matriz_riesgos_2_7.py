"""Matriz reproducible de riesgos del asistente académico ficticio."""

import json


RIESGOS = [
    {
        "id": "R01", "riesgo": "Un fragmento recuperado intenta cambiar las instrucciones del RAG",
        "probabilidad": 4, "impacto": 4,
        "fundamento": "El contexto documental entra al prompt desde un canal de menor confianza.",
        "mitigacion": "Filtro previo y contexto delimitado (Unidad 2.7); respuesta con citas (Unidad 2.5).",
        "supervision": "Revisar el fragmento marcado antes de admitirlo al corpus; sin evidencia aceptada, abstenerse.",
        "responsable": "responsable del corpus",
    },
    {
        "id": "R02", "riesgo": "Una pregunta personal queda expuesta en un registro de consulta",
        "probabilidad": 3, "impacto": 5,
        "fundamento": "El registro histórico de la Unidad 2.5 guardaba pregunta y respuesta completas.",
        "mitigacion": "Nuevos registros con campos mínimos y trace_id (Unidad 2.7); revisar los archivos históricos antes de compartirlos.",
        "supervision": "Revisión humana de registros y accesos antes de publicar evidencia o usar datos reales.",
        "responsable": "responsable de datos",
    },
    {
        "id": "R03", "riesgo": "Una respuesta cita un número de fragmento inexistente o carece de citas",
        "probabilidad": 3, "impacto": 4,
        "fundamento": "La revisión actual comprueba formato y números, no respaldo semántico.",
        "mitigacion": "Validación numérica de citas (Unidad 2.5) y evento de observabilidad (Unidad 2.7).",
        "supervision": "Revisar afirmaciones y fuentes antes de usar la respuesta fuera de la demostración.",
        "responsable": "revisor académico",
    },
    {
        "id": "R04", "riesgo": "El corpus cambia y el índice sigue entregando fragmentos antiguos",
        "probabilidad": 3, "impacto": 3,
        "fundamento": "El índice persistente requiere reconstrucción cuando cambia el corpus.",
        "mitigacion": "Huella y rechazo de índice desactualizado (Unidad 2.5); actualización incremental (Gate 2).",
        "supervision": "Validar el índice y su manifiesto antes de habilitar consultas tras un cambio documental.",
        "responsable": "responsable del corpus",
    },
    {
        "id": "R05", "riesgo": "Se activa una versión de prompt sin revisar su texto exacto",
        "probabilidad": 2, "impacto": 4,
        "fundamento": "Un cambio de instrucciones puede modificar todas las respuestas siguientes.",
        "mitigacion": "Registro de versiones, diff, huella y aprobación persistente (Unidad 2.7).",
        "supervision": "Una persona revisa versión y huella y aprueba antes de activarla.",
        "responsable": "responsable del despliegue",
    },
    {
        "id": "R06", "riesgo": "El consumo de embeddings se interpreta como costo total del RAG",
        "probabilidad": 3, "impacto": 2,
        "fundamento": "El cliente registra tokens de generación, pero no recibe tokens de embeddings aquí.",
        "mitigacion": "Costo de embeddings como null y costo de generación etiquetado como estimado (Unidades 2.5 y 2.7).",
        "supervision": None,
        "responsable": "responsable técnico",
    },
]


def puntaje_riesgo(probabilidad: int, impacto: int) -> int:
    if any(type(valor) is not int or not 1 <= valor <= 5 for valor in (probabilidad, impacto)):
        raise ValueError("Probabilidad e impacto deben ser enteros entre 1 y 5.")
    return probabilidad * impacto


def categoria_riesgo(puntaje: int) -> str:
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad: int, impacto: int) -> bool:
    actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    for p, i in ((probabilidad - 1, impacto), (probabilidad + 1, impacto),
                 (probabilidad, impacto - 1), (probabilidad, impacto + 1)):
        if 1 <= p <= 5 and 1 <= i <= 5 and categoria_riesgo(p * i) != actual:
            return True
    return False


def evaluar_matriz(riesgos=RIESGOS) -> list[dict]:
    if len(riesgos) < 5 or len({r["id"] for r in riesgos}) != len(riesgos):
        raise ValueError("La matriz requiere al menos cinco riesgos con ID único.")
    filas = []
    for riesgo in riesgos:
        fila = dict(riesgo)
        fila["puntaje"] = puntaje_riesgo(fila["probabilidad"], fila["impacto"])
        fila["categoria"] = categoria_riesgo(fila["puntaje"])
        fila["al_limite"] = esta_en_el_limite(fila["probabilidad"], fila["impacto"])
        if fila["categoria"] in ("ALTO", "CRITICO") and not fila["supervision"]:
            raise ValueError(f"{fila['id']} necesita un punto de supervisión.")
        filas.append(fila)
    return sorted(filas, key=lambda r: (-r["puntaje"], r["id"]))


if __name__ == "__main__":
    print(json.dumps(evaluar_matriz(), ensure_ascii=False, indent=2))
