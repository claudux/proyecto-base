"""Tres consultas del agente; --real usa Gemini y consume cuota de API."""

import argparse
from pathlib import Path

from agente_academico import AgenteAcademico


PREGUNTAS = (
    "¿Cuál fue la tasa de aprobación en 2025?",
    "¿Qué significa la tasa de retención?",
    "¿Cuánto aumentó la tasa de aprobación entre 2024 y 2025 y qué ficha respalda el dato?",
)
PREGUNTAS_MEMORIA = (
    "¿Cómo estuvo la aprobación del año 2025?",
    "¿Y la retención?",
)


def crear_modelo(real: bool):
    if not real:
        from modelo_agente_simulado import ModeloAgenteSimulado

        return ModeloAgenteSimulado()

    from langchain_google_genai import ChatGoogleGenerativeAI

    from cliente_gemini.configuracion import Configuracion

    config = Configuracion.desde_entorno()
    return ChatGoogleGenerativeAI(
        model=config.modelo, google_api_key=config.api_key
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real", action="store_true", help="Usa Gemini y consume cuota de API")
    parser.add_argument("--memoria", action="store_true", help="Ejecuta dos preguntas en una misma sesión")
    parser.add_argument("--pregunta", help="Consulta académica única; usa --real para el RAG documental")
    args = parser.parse_args()
    modo = "gemini" if args.real else "simulado"
    nombre_traza = f"trazas_memoria_{modo}.jsonl" if args.memoria else f"trazas_{modo}.jsonl"
    ruta = Path("rag/estado_local") / nombre_traza
    tarifas = None
    if args.real:
        from cliente_gemini.configuracion import Configuracion
        tarifas = Configuracion.desde_entorno().tarifas
    agente = AgenteAcademico(crear_modelo(args.real), archivo_trazas=ruta, tarifas=tarifas)
    preguntas = (args.pregunta,) if args.pregunta else PREGUNTAS_MEMORIA if args.memoria else PREGUNTAS
    for numero, pregunta in enumerate(preguntas, start=1):
        session_id = f"memoria-{modo}" if args.memoria else f"ejemplo-{modo}-{numero}"
        resultado = agente.consultar(pregunta, session_id=session_id)
        print(f"\nConsulta {numero}")
        for accion, _ in resultado["intermediate_steps"]:
            print(f"  Herramienta: {accion.tool}")
        print(f"  Respuesta: {resultado['output']}")
        print(f"  Fuentes: {', '.join(resultado['fuentes']) or 'ninguna'}")
        print(f"  Trace ID: {resultado['trace_id']}")
        costo_agente = resultado["usd_agente_estimado"]
        costo_rag = resultado["usd_rag_estimado"]
        texto_agente = f"USD {costo_agente:.8f}" if costo_agente is not None else "no disponible"
        texto_rag = f"USD {costo_rag:.8f}" if costo_rag is not None else "no disponible"
        print(f"  Costo estimado agente: {texto_agente}")
        print(f"  Costo estimado RAG: {texto_rag}")
    print(f"\nTrazas: {ruta}")


if __name__ == "__main__":
    main()
