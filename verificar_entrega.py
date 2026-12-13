"""Comprueba los siete componentes del entregable de U3.3."""

import json
import re
import subprocess
import sys
from pathlib import Path


SECCIONES = ("Requisitos", "Configuración", "Cómo arrancar", "Cómo comprobar que funciona", "Cómo detener", "Problemas frecuentes")


def comando(*args):
    try:
        return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return subprocess.CompletedProcess(args, 127, "", "comando no disponible")


def ejecutar():
    readme = Path("README.md").read_text(encoding="utf-8")
    ejemplo = Path(".env.example").read_text(encoding="utf-8")
    revision = Path("docs/verificacion_cruzada.md").read_text(encoding="utf-8")
    config = comando("docker", "compose", "config", "--format", "json")
    datos = json.loads(config.stdout) if config.returncode == 0 else None
    servicios = datos.get("services", {}) if datos else {}
    variables = re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.M)
    secciones = re.findall(r"^## (.+)$", readme, re.M)
    puertos = re.findall(r'"127\.0\.0\.1:(\d+):\d+"', Path("compose.yaml").read_text(encoding="utf-8"))
    archivos = ("Dockerfile", ".dockerignore", "compose.yaml", "interfaz/Dockerfile", "interfaz/app.py", "verificar_dockerfile.py", "verificar_imagen.py", "verificar_stack.py", "buscar_secretos.py")
    revision_ok = all(re.search(rf"^- VC-{n} .*: (PASA|FALLA) - .+", revision, re.M) for n in range(1, 7)) and "pendiente" not in revision.lower()
    secretos = comando(sys.executable, "buscar_secretos.py", "asistente-academico/api:0.3.3")
    reglas = [
        ("ENT-1", datos is not None and len(servicios) >= 2 and any("depends_on" in s for s in servicios.values()) and all(not s.get("image", "").endswith(":latest") for s in servicios.values()), "Compose válido con dos servicios"),
        ("ENT-2", all(s in secciones for s in SECCIONES), "seis secciones del README"),
        ("ENT-3", all(v in readme for v in variables), "variables documentadas"),
        ("ENT-4", all(Path(p).is_file() for p in archivos), "archivos del core presentes"),
        ("ENT-5", all(p in readme for p in puertos), "puertos documentados"),
        ("ENT-6", revision_ok, "revisión cruzada real registrada"),
        ("ENT-7", secretos.returncode == 0, "archivos e imagen sin secretos"),
    ]
    for id_, ok, detalle in reglas:
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {detalle}")
    total = sum(ok for _, ok, _ in reglas)
    print(f"{total} de {len(reglas)} comprobaciones cumplidas")
    return total == len(reglas)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar() else 1)
