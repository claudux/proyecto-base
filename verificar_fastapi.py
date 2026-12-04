"""Confirma las dependencias de la Unidad 3.2 en el entorno activo."""

from importlib.metadata import PackageNotFoundError, version

for paquete in ("fastapi", "uvicorn", "pydantic", "httpx", "httpx2", "pytest"):
    try:
        print(paquete, version(paquete))
    except PackageNotFoundError:
        raise SystemExit(f"Falta {paquete}. Ejecuta: python -m pip install -r requirements.txt") from None

from fastapi import FastAPI  # noqa: E402
from pydantic import BaseModel  # noqa: E402

print("Importaciones correctas")
