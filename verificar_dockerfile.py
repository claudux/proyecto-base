"""Comprueba siete reglas básicas del Dockerfile, sin necesitar Docker."""

import re
import sys
from pathlib import Path


def verificar(ruta: Path) -> bool:
    if not ruta.is_file():
        print(f"FALLA: no existe {ruta}")
        return False
    texto = re.sub(r"\\\r?\n", " ", ruta.read_text(encoding="utf-8"))
    lineas = [s.strip() for s in texto.splitlines() if s.strip() and not s.lstrip().startswith("#")]
    ins = [(s.split(maxsplit=1)[0].upper(), s.split(maxsplit=1)[1] if " " in s else "") for s in lineas]
    imagenes = [v.split()[0] for n, v in ins if n == "FROM"]
    copias = [(i, v) for i, (n, v) in enumerate(ins) if n == "COPY"]
    pip = next((i for i, (n, v) in enumerate(ins) if n == "RUN" and "pip install" in v), -1)
    req = next((i for i, v in copias if "requirements.txt" in v), -1)
    codigo = [i for i, v in copias if "requirements.txt" not in v]
    usuarios = [v.split()[0] for n, v in ins if n == "USER"]
    ignore = ruta.parent / ".dockerignore"
    ignorados = set(ignore.read_text(encoding="utf-8").splitlines()) if ignore.is_file() else set()
    reglas = [
        ("DF-1", bool(imagenes) and all(":" in x and not x.endswith(":latest") for x in imagenes), "imagen base con versión"),
        ("DF-2", req >= 0 and pip > req and bool(codigo) and all(i > pip for i in codigo), "dependencias antes del código"),
        ("DF-3", any(n in {"CMD", "ENTRYPOINT"} and "0.0.0.0" in v for n, v in ins), "escucha en 0.0.0.0"),
        ("DF-4", bool(usuarios) and usuarios[-1] not in {"root", "0"}, "usuario sin privilegios"),
        ("DF-5", not any(n in {"ARG", "ENV"} and re.search(r"(?:KEY|TOKEN|SECRET|PASSWORD)", v.split("=")[0], re.I) for n, v in ins), "sin secretos de construcción"),
        ("DF-6", {".env", ".git", ".venv"} <= ignorados, ".dockerignore protege archivos sensibles"),
        ("DF-7", any(n == "HEALTHCHECK" and "/salud" in v for n, v in ins), "HEALTHCHECK usa /salud"),
    ]
    for id_, ok, nombre in reglas:
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {nombre}")
    total = sum(ok for _, ok, _ in reglas)
    print(f"{total} de {len(reglas)} reglas cumplidas ({ruta})")
    return total == len(reglas)


if __name__ == "__main__":
    raise SystemExit(0 if verificar(Path(sys.argv[1] if len(sys.argv) > 1 else "Dockerfile")) else 1)
