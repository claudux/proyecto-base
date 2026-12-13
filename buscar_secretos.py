"""Comprueba exclusiones y busca valores de clave en archivos versionados e imagen."""

import json
import re
import subprocess
import sys
from pathlib import Path


PATRON_CLAVE = re.compile(r"(?:AIza[\w-]{20,}|sk-[\w-]{20,})")
PATRON_ASIGNACION = re.compile(r"^(?:export\s+)?[A-Z][A-Z0-9_]*(?:API_KEY|TOKEN|PASSWORD|SECRET)\s*=\s*['\"]([^'\"]{12,})['\"]\s*$")
RUTAS_TEXTO = {".py", ".md", ".txt", ".yaml", ".yml", ".json", ".toml", ".example", ".dockerignore", ".gitignore"}


def comando(*args):
    try:
        return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return subprocess.CompletedProcess(args, 127, "", "comando no disponible")


def main(imagen=None):
    gitignore = Path(".gitignore").read_text(encoding="utf-8") if Path(".gitignore").exists() else ""
    ejemplo = Path(".env.example")
    seguido = comando("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    archivos = [Path(s) for s in seguido.stdout.split("\0") if s] if seguido.returncode == 0 else []
    hallazgos = []
    for ruta in archivos:
        if not ruta.is_file() or (ruta.suffix not in RUTAS_TEXTO and ruta.name not in {"Dockerfile", ".dockerignore", ".gitignore"}):
            continue
        if ruta.stat().st_size > 2_000_000:
            continue
        for numero, linea in enumerate(ruta.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if linea.lstrip().startswith(("#", "//")):
                continue
            if PATRON_CLAVE.search(linea) or PATRON_ASIGNACION.match(linea.strip()):
                hallazgos.append(f"{ruta}:{numero}")
    reglas = [
        ("SEC-1", seguido.returncode == 0 and not hallazgos, f"archivos sin valores sospechosos; hallazgos: {hallazgos}"),
        ("SEC-2", ".env" in gitignore.splitlines(), ".env figura en .gitignore"),
        ("SEC-3", comando("git", "ls-files", "--error-unmatch", ".env").returncode != 0, "git no sigue .env"),
        ("SEC-4", ejemplo.is_file() and re.search(r"^GEMINI_API_KEY=\s*$", ejemplo.read_text(encoding="utf-8"), re.M) is not None, ".env.example deja vacía la clave"),
    ]
    if imagen:
        inspeccion = comando("docker", "image", "inspect", imagen)
        historial = comando("docker", "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
        if inspeccion.returncode == 0 and historial.returncode == 0:
            datos = json.loads(inspeccion.stdout)[0]
            env = "\n".join(datos.get("Config", {}).get("Env", []))
            marca = re.compile(r"(?:GEMINI_API_KEY|TOKEN|PASSWORD|SECRET)=([^\s]+)", re.I)
            sospechoso = any(m.group(1) not in {"''", '""'} for m in marca.finditer(env + "\n" + historial.stdout)) or bool(PATRON_CLAVE.search(historial.stdout))
            reglas.append(("SEC-5", not sospechoso, "metadatos de imagen sin valor de secreto"))
        else:
            reglas.append(("SEC-5", False, "no se pudo inspeccionar la imagen"))
    else:
        reglas.append(("SEC-5", False, "indica una imagen para completar esta comprobación"))
    for id_, ok, evidencia in reglas:
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {evidencia}")
    total = sum(ok for _, ok, _ in reglas)
    print(f"{total} de {len(reglas)} comprobaciones cumplidas")
    return total == len(reglas)


if __name__ == "__main__":
    raise SystemExit(0 if main(sys.argv[1] if len(sys.argv) > 1 else None) else 1)
