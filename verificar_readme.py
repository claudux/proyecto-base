"""Cruza la guía de uso con los archivos, los puertos y el contrato local."""

import re
from pathlib import Path
from urllib.parse import unquote

from buscar_secretos import PATRON_CLAVE
from generar_api_md import generar

SECCIONES = {
    "Requisitos", "Instalación", "Configuración", "Cómo arrancar", "Cómo comprobar que funciona",
    "Pruebas", "Cómo detener", "Decisiones técnicas", "Limitaciones conocidas",
    "Estructura del repositorio", "Problemas frecuentes",
}


def enlaces_locales(texto):
    for destino in re.findall(r"\]\(([^)]+)\)", texto):
        ruta = unquote(destino.split("#", 1)[0])
        if ruta and not re.match(r"^[a-z]+:", ruta, re.I):
            yield ruta


def verificar(texto):
    secciones = set(re.findall(r"^## (.+)$", texto, re.M))
    ejemplo = Path(".env.example").read_text(encoding="utf-8")
    compose = Path("compose.yaml").read_text(encoding="utf-8")
    variables = set(re.findall(r"^\s*#?\s*([A-Z][A-Z0-9_]*)=", ejemplo, re.M))
    variables.update(re.findall(r"^      ([A-Z][A-Z0-9_]*):", compose, re.M))
    comandos = re.findall(r"(?m)^\S+.*?\s((?:verificar_\w+|generar_api_md)\.py)(?:\s|$)", texto)
    enlaces = list(enlaces_locales(texto))
    puertos = set(re.findall(r'127\.0\.0\.1:(\d+):\d+', compose))
    bases = [re.search(r"FROM python:(\d+\.\d+)", Path(ruta).read_text(encoding="utf-8"))
             for ruta in ("Dockerfile", "interfaz/Dockerfile")]
    return (
        (SECCIONES <= secciones, "secciones de instalación, operación y mantenimiento"),
        (bool(variables) and all(re.search(rf"\b{nombre}\b", texto) for nombre in variables), "variables documentadas"),
        (bool(comandos) and all(Path(ruta).is_file() for ruta in comandos)
         and "requirements-dev.txt" in texto and Path("requirements-dev.txt").is_file(), "comandos con archivos existentes"),
        (bool(enlaces) and all(Path(ruta).exists() for ruta in enlaces), "enlaces locales vigentes"),
        (bool(puertos) and all(f"127.0.0.1:{puerto}" in texto for puerto in puertos), "puertos de Compose documentados"),
        (not PATRON_CLAVE.search(texto) and not re.search(r"\bGEMINI_API_KEY\s*=\s*\S+", texto), "sin valores de credenciales"),
        (all(base and f"Python {base[1]}" in texto for base in bases), "versión de Python coincide con las imágenes"),
        ("-m pytest" in texto and "[referencia de la API](docs/api.md)" in texto
         and Path("docs/api.md").is_file() and Path("docs/api.md").read_text(encoding="utf-8") == generar(),
         "comando de pruebas y referencia API comprobada en memoria"),
    )


def main():
    reglas = verificar(Path("README.md").read_text(encoding="utf-8"))
    for numero, (ok, detalle) in enumerate(reglas, 1):
        print(f"{'PASA' if ok else 'FALLA'} README-{numero} {detalle}")
    print(f"{sum(ok for ok, _ in reglas)} de {len(reglas)} comprobaciones cumplidas")
    return all(ok for ok, _ in reglas)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
