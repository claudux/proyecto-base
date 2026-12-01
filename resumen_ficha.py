"""Resumen objetivo para la revisión de la ficha."""

from ficha_datos import cargar


def resumir(ficha):
    exigidos = set(ficha["cajones"]["Imprescindible"] or []) | set(ficha["rnf"])
    cubiertos = {c["cubre"] for c in ficha["criterios"]}
    pruebas = {cid for h in ficha["hitos"] for cid in h["criterios"]}
    criterios = {c["id"] for c in ficha["criterios"]}
    sin_criterio = sorted(exigidos - cubiertos)
    sin_hito = sorted(criterios - pruebas)
    hitos_sin_criterio = [h["id"] for h in ficha["hitos"] if not h["criterios"]]
    horas = sum(h["horas"] for h in ficha["hitos"])
    tope = (ficha["disponibles"] or 0) - (ficha["margen"] or 0)
    return (
        f"RF: {len(ficha['rf'])} | RNF: {len(ficha['rnf'])}\n"
        f"Alcance: imprescindibles {len(ficha['cajones']['Imprescindible'] or [])}, "
        f"deseables {len(ficha['cajones']['Deseable'] or [])}, "
        f"fuera de alcance {len(ficha['cajones']['Fuera de alcance'] or [])}\n"
        f"Criterios de aceptación: {len(ficha['criterios'])}\n"
        f"Imprescindibles y RNF sin criterio: {', '.join(sin_criterio) or 'ninguno'}\n"
        f"Hitos: {len(ficha['hitos'])} | Horas planificadas: {horas:g} h de {tope:g} h posibles\n"
        f"Criterios que ningún hito comprueba: {', '.join(sin_hito) or 'ninguno'}\n"
        f"Hitos sin criterio: {', '.join(hitos_sin_criterio) or 'ninguno'}"
    )


if __name__ == "__main__":
    print(resumir(cargar()))
