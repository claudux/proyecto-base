"""Genera la evidencia de U3.4 y conserva las observaciones manuales."""

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from buscar_secretos import PATRON_ASIGNACION, PATRON_CLAVE
from ejecutar_escenarios import cumplidos
from verificar_ejecucion import verificar

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO, FIN = "<!-- AUTO:INICIO -->", "<!-- AUTO:FIN -->"


def comando(*args):
    return subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace", check=True).stdout.strip()


def huella():
    """Identifica las fuentes y entradas de la ejecución sin leer .env."""
    patrones = ("*.py", "Dockerfile", ".dockerignore", "compose.yaml", "requirements*.txt",
                "servicio/*.py", "interfaz/*", "cliente_gemini/*.py", "rag/*.py", "rag/corpus/*.md",
                "tests/**/*.py", "docs/casos_aceptacion_u3_1.md", "docs/bitacora_ajustes.md")
    rutas = sorted({ruta for patron in patrones for ruta in Path(".").glob(patron) if ruta.is_file()})
    resumen = hashlib.sha256()
    for ruta in rutas:
        contenido = ruta.read_bytes().replace(b"\r\n", b"\n")
        resumen.update(ruta.as_posix().encode() + b"\0" + hashlib.sha256(contenido).digest())
    return resumen.hexdigest()


def referencia_git():
    """Comprueba la procedencia solo cuando el autor solicita esta opción."""
    commit = comando("git", "rev-parse", "HEAD")
    cambios = comando("git", "status", "--porcelain", "--untracked-files=all", "--",
                      ".", ":(exclude)docs/registro_ejecucion.md")
    if cambios:
        raise ValueError("Hay cambios sin confirmar fuera del registro de ejecución.")
    if comando("git", "ls-files", "--", ".env"):
        raise ValueError("El archivo .env está versionado.")
    return commit


def sin_secretos(texto):
    return not PATRON_CLAVE.search(texto) and not any(
        PATRON_ASIGNACION.match(linea.strip()) for linea in texto.splitlines()
    ) and not re.search(
        r"(?im)^\s*`?(?:[A-Z0-9_]+_)?(?:API_KEY|TOKEN|SECRET|PASSWORD)\s*=\s*[^\s`<>]+", texto
    )


def imagenes(proyecto):
    compose = ["docker", "compose"]
    if proyecto:
        compose += ["-p", proyecto]
    salida = comando(*compose, "ps", "--format", "json")
    filas = json.loads(salida) if salida.startswith("[") else [json.loads(linea) for linea in salida.splitlines()]
    servicios = {fila["Service"]: fila for fila in filas}
    if set(servicios) != {"api", "interfaz"} or any(fila.get("Health") != "healthy" for fila in filas):
        raise ValueError("La composición debe tener la API y la interfaz en estado healthy.")
    return [
        f"| {nombre} | {fila['Image']} | {comando('docker', 'inspect', '--format', '{{.Image}}', fila['ID'])} |"
        for nombre, fila in sorted(servicios.items())
    ]


def registrar(proyecto, confirmar_git):
    commit = referencia_git() if confirmar_git else "pendiente de confirmación manual"
    antes = huella()
    contenedores = imagenes(proyecto)
    valido, resultados, segundos = verificar()
    if not valido:
        raise ValueError("La ejecución debe cumplir las cinco comprobaciones.")
    salida = comando(sys.executable, "-m", "pytest", "-q")
    pruebas = re.search(r"(\d+) passed", salida)
    if not pruebas:
        raise ValueError("No se encontró el recuento de pruebas aprobadas.")
    if huella() != antes or imagenes(proyecto) != contenedores or (confirmar_git and referencia_git() != commit):
        raise ValueError("El código o las imágenes cambiaron durante la corrida.")
    anterior = REGISTRO.read_text(encoding="utf-8")
    if anterior.count(INICIO) != 1 or anterior.count(FIN) != 1 or anterior.index(INICIO) > anterior.index(FIN):
        raise ValueError("El registro debe tener una única zona automática.")
    filas = [
        "## Ejecución", "", "| Campo | Valor |", "| --- | --- |",
        f"| Fecha UTC | {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit} |", f"| SHA-256 de los archivos evaluados | {antes} |",
        f"| Python del verificador | {platform.python_version()} |",
        f"| Compose | {comando('docker', 'compose', 'version', '--short')} |",
        "", "| Servicio | Imagen activa | ID de imagen |", "| --- | --- | --- |",
        *contenedores,
        "", "## Componentes", "", "| Componente | Modo | Detalle |", "| --- | --- | --- |",
        "| Interfaz | real | HTTP al endpoint del formulario |",
        "| API | real | FastAPI y contrato de U3.2 |",
        "| Catálogo y corpus | simulado | Datos ficticios del proyecto |",
        "| Respuesta local | simulado | Reglas deterministas, sin llamadas a Gemini |",
        "", "## Resultados", "",
        f"- Escenarios: {cumplidos(resultados)} de {len(resultados)} cumplidos en {segundos:.2f} s.",
        f"- Pruebas automáticas: {pruebas[1]} pasan, 0 fallan.",
        "- Dos corridas con el mismo resultado por escenario.",
        "", "| Escenario | Resultado |", "| --- | --- |",
        *(f"| {id_} | {'falla' if motivos else 'pasa'} |" for id_, motivos in resultados.items()),
    ]
    texto = anterior.split(INICIO)[0] + INICIO + "\n\n" + "\n".join(filas) + "\n\n" + FIN + anterior.split(FIN)[1]
    if not sin_secretos(texto):
        raise ValueError("El registro contiene un valor con forma de credencial.")
    temporal = REGISTRO.with_suffix(".tmp")
    temporal.write_text(texto, encoding="utf-8")
    temporal.replace(REGISTRO)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proyecto", help="Nombre de proyecto Compose si se usó -p")
    parser.add_argument("--confirmar-git", action="store_true",
                        help="Lee el commit y comprueba los cambios solo si el autor lo solicita")
    args = parser.parse_args()
    try:
        registrar(args.proyecto, args.confirmar_git)
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"FALLA al ejecutar {error.cmd[0]} (código {error.returncode}).") from None
    except (ValueError, OSError) as error:
        raise SystemExit(f"FALLA: {error}") from None
    print(f"Registro generado en {REGISTRO}")
