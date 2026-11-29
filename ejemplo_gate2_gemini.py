"""Dos consultas reales para mostrar una respuesta respaldada y una abstención."""

from pathlib import Path

from langchain_google_genai import ChatGoogleGenerativeAI

from agente_academico import AgenteAcademico
from cliente_gemini.configuracion import Configuracion
from rag.observabilidad import configurar_logging


CASOS = (
    ("Dato disponible", "¿Cuál fue la tasa de aprobación en 2025?"),
    ("Dato ausente", "¿Quién es el rector de la institución?"),
)


def main() -> None:
    # Los eventos siguen en JSONL; la consola queda legible para la captura.
    configurar_logging(mostrar_consola=False)
    configuracion = Configuracion.desde_entorno()
    modelo = ChatGoogleGenerativeAI(
        model=configuracion.modelo,
        google_api_key=configuracion.api_key,
    )
    agente = AgenteAcademico(
        modelo,
        archivo_trazas=Path("rag/estado_local/gate2_gemini.jsonl"),
        tarifas=configuracion.tarifas,
    )

    resultados = []
    for numero, (caso, pregunta) in enumerate(CASOS, start=1):
        # Sesiones distintas evitan que la segunda pregunta use la primera como evidencia.
        resultado = agente.consultar(pregunta, session_id=f"gate2-caso-{numero}")
        resultados.append(resultado)
        herramientas = [accion.tool for accion, _ in resultado.get("intermediate_steps", [])]
        print(f"\nCaso {numero}: {caso}")
        print(f"Pregunta: {pregunta}")
        print(f"Respuesta: {resultado['output']}")
        print(f"Fuentes: {', '.join(resultado['fuentes']) or 'ninguna'}")
        print(f"Herramientas: {', '.join(herramientas) or 'ninguna'}")
        print(f"Estado: {resultado['estado']}")
        print(f"Trace ID: {resultado['trace_id']}")

    correcto = (
        resultados[0]["estado"] == "respondida" and bool(resultados[0]["fuentes"])
        and resultados[1]["estado"] == "sin_evidencia" and not resultados[1]["fuentes"]
    )
    print(f"\nEnsayo: {'correcto' if correcto else 'revisar resultados'}")
    print("Trazas locales: rag/estado_local/gate2_gemini.jsonl")
    if not correcto:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
