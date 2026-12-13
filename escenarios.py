"""Escenarios de U3.4 por el mismo endpoint que usa el formulario web."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Escenario:
    id: str
    categoria: str
    pregunta: str
    contiene: tuple[str, ...] = ()
    fuentes: tuple[str, ...] = ()
    http: int = 200


def casos_fijos():
    """Lee las preguntas y fuentes de U3.1 sin duplicar ni editar su tabla."""
    tabla = Path(__file__).resolve().parent / "docs/casos_aceptacion_u3_1.md"
    controles = {
        "01": ("68 % en 2024", "74 % en 2025", "subió 6 puntos porcentuales"),
        "02": ("2025: 74 %",),
        "03": ("82 % en 2024", "85 % en 2025", "subió 3 puntos porcentuales"),
        "04": ("90 % en 2024", "92 % en 2025", "subió 2 puntos porcentuales"),
        "05": ("2024: 82 %",),
        "06": ("aprobados sobre estudiantes evaluados", "excluye convalidaciones"),
        "07": ("asistencias registradas sobre sesiones programadas",),
        "08": ("continúan matriculados al período siguiente",),
        "09": ("información suficiente",),
        "10": ("información suficiente",),
    }
    casos = []
    for linea in tabla.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("| "):
            continue
        id_, pregunta, _, fuentes = (celda.strip() for celda in linea.strip("|").split("|"))
        if id_ not in controles:
            continue
        citas = () if fuentes == "Ninguna" else tuple(f.strip().strip("`") for f in fuentes.split("/"))
        categoria = "fuera de alcance" if not citas else "documental" if len(citas) > 1 else "indicador"
        casos.append(Escenario(f"E-{id_}", categoria, pregunta, controles[id_], citas))
    if len(casos) != len(controles):
        raise ValueError("La tabla fija de U3.1 no contiene los diez casos esperados.")
    return casos


ESCENARIOS = [
    *casos_fijos(),
    Escenario("E-11", "variante", "¿Qué variación tuvo la tasa de aprobación de 2024 a 2025?",
              ("68 % en 2024", "74 % en 2025", "subió 6 puntos porcentuales"), ("FICHA-A",)),
    Escenario("E-12", "variante", "¿Qué diferencia hubo en la tasa de asistencia de 2024 a 2025?",
              ("82 % en 2024", "85 % en 2025", "subió 3 puntos porcentuales"), ("REG-B",)),
    Escenario("E-13", "error esperado", "   ", http=422),
    Escenario("E-14", "error esperado", "a" * 501, http=422),
    Escenario("E-15", "control", "¿Cuál fue la variación de retención de 2025 a 2024?",
              ("92 % en 2025", "90 % en 2024", "bajó 2 puntos porcentuales"), ("FICHA-C",)),
    Escenario("E-16", "control", "¿Qué diferencia hubo en aprobación de 2025 a 2026?",
              ("información suficiente",)),
]
