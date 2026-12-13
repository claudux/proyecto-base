"""Levanta Compose, comprueba ambos servicios y apaga solo la pila que creó."""

import json
import subprocess
import sys

import httpx2

from casos import CASOS, ejecutar_caso


def compose(*args):
    try:
        return subprocess.run(["docker", "compose", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return subprocess.CompletedProcess(args, 127, "", "comando docker no disponible")


def ejecutar():
    reglas = []
    config = compose("config", "--format", "json")
    valida = config.returncode == 0
    reglas.append(("ST-1", valida, "composición válida"))
    if not valida:
        print("FALLA ST-1: docker compose config no responde; comprueba Docker.")
        return False
    datos = json.loads(config.stdout)
    reglas.append(("ST-2", {"api", "interfaz"} <= set(datos["services"]), "dos servicios declarados"))
    previo = compose("ps", "--status", "running", "--format", "json")
    if previo.returncode == 0 and previo.stdout.strip() not in {"", "[]"}:
        print("FALLA: ya hay servicios de esta composición activos; apágalos antes de ejecutar el verificador.")
        return False
    intento_arranque = False
    try:
        intento_arranque = True
        up = compose("up", "-d", "--build", "--wait", "--wait-timeout", "180")
        iniciado = up.returncode == 0
        reglas.append(("ST-3", iniciado, "arranque y salud de ambos servicios"))
        if not iniciado:
            print("FALLA ST-3: revisa docker compose logs.")
        else:
            with httpx2.Client(timeout=15) as cliente:
                try:
                    api = cliente.get("http://127.0.0.1:8000/salud")
                    reglas.append(("ST-4", api.status_code == 200 and api.json().get("modo") == "local", "API local disponible"))
                    interfaz = cliente.get("http://127.0.0.1:8080/")
                    reglas.append(("ST-5", interfaz.status_code == 200 and "Asistente académico" in interfaz.text, "interfaz disponible"))
                    with httpx2.Client(base_url="http://127.0.0.1:8000", timeout=10) as api_cliente:
                        casos = [ejecutar_caso(api_cliente, caso)[0] for caso in CASOS]
                    reglas.append(("ST-6", all(casos), f"{sum(casos)} de {len(casos)} casos HTTP"))
                except httpx2.RequestError:
                    reglas.extend((id_, False, "servicio no responde") for id_ in ("ST-4", "ST-5", "ST-6"))
    finally:
        if intento_arranque:
            down = compose("down")
            reglas.append(("ST-7", down.returncode == 0, "apagado limpio"))
    for id_, ok, detalle in reglas:
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {detalle}")
    print(f"{sum(ok for _, ok, _ in reglas)} de {len(reglas)} comprobaciones cumplidas")
    return len(reglas) == 7 and all(ok for _, ok, _ in reglas)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar() else 1)
