from pathlib import Path

from ejecutar_matriz import ejecutar, huella
from matriz_pruebas import MATRIZ
from servicio import logica


def test_matriz_detecta_una_regresion_en_la_fuente(monkeypatch):
    original = logica._consulta_local

    def sin_fuente(pregunta):
        return {**original(pregunta), "fuentes": []}

    monkeypatch.setenv("SERVICIO_MODO", "local")
    monkeypatch.setattr(logica, "_consulta_local", sin_fuente)
    estado, hallazgos = ejecutar()["MP-01"]
    assert estado == 200
    assert hallazgos == ["contrato JSON distinto del esperado"]


def test_huella_cambia_con_la_expectativa():
    fila = list(MATRIZ[0])
    fila[6] = 404
    assert huella([fila, *MATRIZ[1:]]) != huella()


def test_evidencia_documental_de_retencion():
    fragmento = MATRIZ[1][-1][0]
    assert fragmento in Path("rag/corpus/03_retencion.md").read_text(encoding="utf-8")
    assert fragmento in logica._consulta_local(MATRIZ[1][5]["pregunta"])["respuesta"]
