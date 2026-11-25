"""Aprobación local y durable antes de cambiar el prompt activo del RAG."""

import argparse
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from .prompts_versionados import ESTADO_LOCAL, VERSIONES, diff_prompts, prompt_activo


CHECKPOINTS = ESTADO_LOCAL.parent / "aprobaciones.sqlite"
DECISIONES = ESTADO_LOCAL.parent / "decisiones_prompts.jsonl"


class Estado(TypedDict, total=False):
    version: str
    sha256: str
    version_actual: str
    aprobador: str
    aprobado: bool
    estado: str


def _registrar_decision(estado: Estado) -> None:
    DECISIONES.parent.mkdir(parents=True, exist_ok=True)
    dato = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "version": estado["version"], "sha256": estado["sha256"],
        "aprobador_declarado": estado["aprobador"],
        "aprobado": estado["aprobado"],
    }
    with DECISIONES.open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(dato, ensure_ascii=False) + "\n")


def construir_grafo():
    def supervisar(estado: Estado):
        decision = interrupt({
            "motivo": "Revisar antes de cambiar el prompt activo del RAG",
            "version_propuesta": estado["version"], "sha256": estado["sha256"],
            "version_actual": estado["version_actual"],
        })
        if not isinstance(decision, dict) or type(decision.get("aprobar")) is not bool:
            raise ValueError("La decisión debe incluir aprobar: true o false.")
        aprobador = decision.get("aprobador")
        if not isinstance(aprobador, str) or not aprobador.strip():
            raise ValueError("Identifica a quien tomó la decisión.")
        return {"aprobado": decision["aprobar"], "aprobador": aprobador.strip()}

    def aplicar(estado: Estado):
        version = VERSIONES[estado["version"]]
        if version.sha256 != estado["sha256"]:
            raise ValueError("El texto del prompt cambió desde que se propuso.")
        if prompt_activo().version != estado["version_actual"]:
            raise ValueError("La versión activa cambió desde que se propuso; crea una propuesta nueva.")
        if estado["aprobado"]:
            ESTADO_LOCAL.parent.mkdir(parents=True, exist_ok=True)
            temporal = ESTADO_LOCAL.with_suffix(".tmp")
            temporal.write_text(json.dumps({"version": version.version, "sha256": version.sha256}) + "\n", encoding="utf-8")
            temporal.replace(ESTADO_LOCAL)
            resultado = "activada"
        else:
            resultado = "rechazada"
        _registrar_decision(estado)
        return {"estado": resultado}

    grafo = StateGraph(Estado)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    return grafo


def proponer(app, version: str) -> dict:
    if version not in VERSIONES:
        raise ValueError(f"Versión desconocida: {version}")
    identificador = f"prompt-{uuid.uuid4().hex}"
    config = {"configurable": {"thread_id": identificador}}
    propuesta = VERSIONES[version]
    resultado = app.invoke({"version": version, "sha256": propuesta.sha256,
                            "version_actual": prompt_activo().version}, config=config)
    assert "__interrupt__" in resultado
    return {"thread_id": identificador, "pendiente": app.get_state(config).interrupts[0].value}


def resolver(app, thread_id: str, *, aprobar: bool, aprobador: str) -> dict:
    config = {"configurable": {"thread_id": thread_id}}
    estado = app.get_state(config)
    if not estado.interrupts or not estado.next:
        raise ValueError("No existe una aprobación pendiente para ese thread_id.")
    version = VERSIONES[estado.values["version"]]
    if version.sha256 != estado.values["sha256"]:
        raise ValueError("La propuesta ya no coincide con el prompt registrado.")
    if prompt_activo().version != estado.values["version_actual"]:
        raise ValueError("La versión activa cambió desde la propuesta; crea una propuesta nueva.")
    return app.invoke(Command(resume={"aprobar": aprobar, "aprobador": aprobador}), config=config)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="accion", required=True)
    propuesta = sub.add_parser("proponer")
    propuesta.add_argument("version", choices=VERSIONES)
    pendiente = sub.add_parser("pendiente")
    pendiente.add_argument("thread_id")
    decision = sub.add_parser("resolver")
    decision.add_argument("thread_id")
    grupo = decision.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--aprobar", action="store_true")
    grupo.add_argument("--rechazar", action="store_true")
    decision.add_argument("--aprobador", required=True)
    sub.add_parser("versiones")
    args = parser.parse_args()
    if args.accion == "versiones":
        print(json.dumps({
            "activa": prompt_activo().version,
            "versiones": {k: {"sha256": v.sha256, "motivo": v.motivo, "fecha": v.fecha}
                         for k, v in VERSIONES.items()},
            "diff_v1_v2": diff_prompts(),
        }, ensure_ascii=False, indent=2))
        return
    CHECKPOINTS.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(CHECKPOINTS, check_same_thread=False) as conexion:
        app = construir_grafo().compile(checkpointer=SqliteSaver(conexion))
        if args.accion == "proponer":
            resultado = proponer(app, args.version)
        elif args.accion == "pendiente":
            config = {"configurable": {"thread_id": args.thread_id}}
            estado = app.get_state(config)
            resultado = estado.interrupts[0].value if estado.interrupts else {"pendiente": False}
        else:
            resultado = resolver(app, args.thread_id, aprobar=args.aprobar, aprobador=args.aprobador)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
