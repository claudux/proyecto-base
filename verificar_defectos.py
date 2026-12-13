"""Comprueba cuatro defectos deliberados sobre una copia temporal sin credenciales."""

import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

RAIZ = Path(__file__).resolve().parent
DEFECTOS = {
    "catalogo": ('"valores": valores,', '"valores": {},'),
    "consulta_local": ('"fuentes": [dato.fuente_id, documento],', '"fuentes": [dato.fuente_id],'),
    "adaptador": ('"trace_id": resultado["trace_id"],', '"trace_id": None,'),
    "configuracion": ('os.getenv("SERVICIO_MODO", "local")', 'os.getenv("SERVICIO_MODO", "gemini")'),
}


def ejecutar():
    resultados = {}
    codigo = (RAIZ / "servicio/logica.py").read_text(encoding="utf-8")
    with TemporaryDirectory(prefix="u34-defectos-") as temporal:
        copia = Path(temporal)
        excluir = shutil.ignore_patterns("__pycache__", ".env*", "*.pyc")
        for carpeta in ("servicio", "cliente_gemini", "rag/corpus", "tests/parciales"):
            shutil.copytree(RAIZ / carpeta, copia / carpeta, ignore=excluir)
        shutil.copy2(RAIZ / "datos_agente_academico.py", copia)
        shutil.copy2(RAIZ / "tests/conftest.py", copia / "tests")
        for nombre, (original, defecto) in DEFECTOS.items():
            if codigo.count(original) != 1:
                raise ValueError(f"El original del defecto {nombre} debe aparecer una vez.")
            archivo = copia / "servicio/logica.py"
            prueba = f"tests/parciales/test_{nombre}.py"
            comando = [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", prueba]
            archivo.write_text(codigo, encoding="utf-8")
            base = subprocess.run(comando, cwd=copia, capture_output=True, text=True, encoding="utf-8", errors="replace")
            archivo.write_text(codigo.replace(original, defecto), encoding="utf-8")
            cambio = subprocess.run(comando, cwd=copia, capture_output=True, text=True, encoding="utf-8", errors="replace")
            resultados[nombre] = base.returncode == 0 and cambio.returncode == 1 and "FAILED " in cambio.stdout
            print(f"{'PASA' if resultados[nombre] else 'FALLA'} defecto {nombre}")
    return resultados


if __name__ == "__main__":
    raise SystemExit(0 if all(ejecutar().values()) else 1)
