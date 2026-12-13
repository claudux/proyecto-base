"""Evidencia y riesgo residual para los seis riesgos de U2.7 y la fuga en salida."""

from matriz_riesgos_2_7 import RIESGOS as BASE

ALCANCE = {
    "R01": ("parcial", (3, 4), ("tests/test_gate2_agente.py::test_ensayo_integrado_chroma_filtro_y_agente",
                               "tests/parciales/test_fundamentacion.py::test_entrada_marcada_no_llega_al_modelo_ni_al_historial"),
            "Corpus: revisar fragmentos nuevos antes de incorporarlos. Las reglas cubren patrones conocidos."),
    "R02": ("parcial", (2, 5), ("tests/test_gate2_agente.py::test_agente_usa_rag_y_vincula_trazas_sin_exponer_pregunta",
                               "tests/test_servicio.py::test_error_no_repite_valor_recibido"),
            "Datos: revisar los registros antes de publicar evidencia, incluidos los históricos."),
    "R03": ("parcial", (3, 3), ("tests/parciales/test_fundamentacion.py",),
            "Revisor académico: contrastar los diez casos fijos antes de cada entrega. H-04 y H-05 requieren revisión humana."),
    "R04": ("verificado", (2, 3), ("tests/test_gate2_indice.py",),
            "Corpus: comprobar el manifiesto al actualizar documentos. La prueba usa un índice local."),
    "R05": ("verificado", (1, 4), ("tests/test_unidad_2_7.py::test_aprobacion_durable_y_rechazo_no_cambia_version",),
            "Despliegue: revisar versión y huella antes de activar cambios."),
    "R06": ("parcial", (2, 2), ("tests/test_unidad_2_7.py::test_consumo_ausente_y_error_no_filtran_contenido",),
            "Responsable técnico: revisar los costos al cambiar de proveedor. Los embeddings siguen sin medición."),
    "R07": ("parcial", (2, 5), ("tests/parciales/test_fundamentacion.py::test_credencial_sintetica_no_llega_a_la_api",),
            "Seguridad: revisar antes de publicar. El control cubre la credencial literal, no variantes transformadas."),
}

AMPLIACIONES = {
    "R01": "El agente también descarta entradas reconocidas por el filtro antes de llamar al modelo.",
    "R03": "U3.5 bloquea códigos no observados y cifras contradictorias reconocibles.",
}

RIESGOS = [
    *(dict(riesgo, mitigacion=f"{riesgo['mitigacion']} {AMPLIACIONES[riesgo['id']]}")
      if riesgo["id"] in AMPLIACIONES else riesgo for riesgo in BASE),
    {"id": "R07", "riesgo": "La respuesta del modelo contiene la credencial del proveedor",
     "probabilidad": 3, "impacto": 5,
     "mitigacion": "Abstenerse si la salida contiene el valor literal de la credencial configurada."},
]
