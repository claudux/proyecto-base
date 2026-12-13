"""Construye externamente la imagen y comprueba el contenedor en el puerto 8099."""

import json
import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso


NOMBRE = "verificacion-u33-api"
BASE = "http://127.0.0.1:8099"


def docker(*args):
    try:
        return subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return subprocess.CompletedProcess(args, 127, "", "comando docker no disponible")


def ejecutar(imagen):
    reglas = []
    if docker("container", "inspect", NOMBRE).returncode == 0:
        print(f"FALLA: ya existe el contenedor {NOMBRE}; elimínalo antes de verificar.")
        return False
    iniciado = False
    try:
        arranque = docker("run", "-d", "--name", NOMBRE, "-p", "127.0.0.1:8099:8000", "-e", "SERVICIO_MODO=local", imagen)
        reglas.append(("IM-1", arranque.returncode == 0, "contenedor arrancó"))
        if arranque.returncode != 0:
            print("No se pudo arrancar la imagen; revisa docker logs y el puerto 8099.")
            return False
        iniciado = True
        sano = False
        for _ in range(30):
            estado = docker("inspect", "-f", "{{.State.Health.Status}}", NOMBRE)
            if estado.returncode == 0 and estado.stdout.strip() == "healthy":
                sano = True
                break
            time.sleep(1)
        reglas.append(("IM-2", sano, "HEALTHCHECK alcanza healthy"))
        inspeccion = docker("inspect", NOMBRE)
        usuario = json.loads(inspeccion.stdout)[0]["Config"].get("User", "") if inspeccion.returncode == 0 else ""
        reglas.append(("IM-3", usuario not in {"", "0", "root"}, "usuario sin privilegios"))
        with httpx2.Client(base_url=BASE, timeout=10) as cliente:
            try:
                salud = cliente.get("/salud")
                reglas.append(("IM-4", salud.status_code == 200 and salud.json().get("modo") == "local", "API responde en modo local"))
                docs = cliente.get("/openapi.json")
                reglas.append(("IM-5", docs.status_code == 200, "OpenAPI disponible"))
                casos = [ejecutar_caso(cliente, caso)[0] for caso in CASOS]
                reglas.append(("IM-6", all(casos), f"{sum(casos)} de {len(casos)} casos HTTP"))
            except httpx2.RequestError:
                reglas.extend((id_, False, "API no responde") for id_ in ("IM-4", "IM-5", "IM-6"))
    finally:
        if iniciado:
            docker("rm", "-f", NOMBRE)
    for id_, ok, detalle in reglas:
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {detalle}")
    print(f"{sum(ok for _, ok, _ in reglas)} de {len(reglas)} comprobaciones cumplidas")
    return len(reglas) == 6 and all(ok for _, ok, _ in reglas)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(sys.argv[1] if len(sys.argv) > 1 else "asistente-academico/api:0.3.3") else 1)
