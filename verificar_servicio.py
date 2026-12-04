"""Comprobación breve del hito FastAPI, sin iniciar un servidor."""

from fastapi.testclient import TestClient

from servicio.logica import modo_consulta
from servicio.main import app


def verificar():
    cliente = TestClient(app)
    esquema = cliente.get("/openapi.json").json()
    rutas = esquema["paths"]
    pruebas = [
        ("cuatro rutas documentadas", len(rutas) == 4),
        ("ejemplo de entrada", bool(rutas["/consulta"]["post"]["requestBody"])),
        ("errores documentados", "422" in rutas["/consulta"]["post"]["responses"]),
        ("salud", cliente.get("/salud").status_code == 200),
        ("consulta con fuente", "FICHA-A" in cliente.post("/consulta", json={"pregunta": "¿Cómo cambió la tasa de aprobación entre 2024 y 2025?"}).text),
        ("definición documental", "03_retencion.md" in cliente.post("/consulta", json={"pregunta": "¿Qué documento define la tasa de retención?"}).text),
        ("abstención", cliente.post("/consulta", json={"pregunta": "¿Quién es el rector?"}).json()["fuentes"] == []),
        ("fuente y catálogo", cliente.get("/fuentes/FICHA-A").status_code == 200 and cliente.get("/indicadores/aprobacion").status_code == 200),
    ]
    for nombre, pasa in pruebas:
        print(("PASA" if pasa else "FALLA") + ": " + nombre)
    print(f"{sum(pasa for _, pasa in pruebas)} de {len(pruebas)} comprobaciones cumplidas")
    return all(pasa for _, pasa in pruebas)


if __name__ == "__main__":
    if modo_consulta() != "local":
        raise SystemExit("La verificación reproducible requiere SERVICIO_MODO=local")
    if not verificar():
        raise SystemExit(1)
