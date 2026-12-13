"""Revisa la evidencia de U3.4 sin levantar la composición."""

import argparse
import re
import subprocess

from escenarios import ESCENARIOS
from registrar_ejecucion import FIN, INICIO, REGISTRO, comando, huella, sin_secretos


def verificar(confirmar_git):
    texto = REGISTRO.read_text(encoding="utf-8")
    estructura = texto.count(INICIO) == texto.count(FIN) == 1 and texto.index(INICIO) < texto.index(FIN)
    automatico = texto.split(INICIO, 1)[1].split(FIN, 1)[0] if estructura else ""
    manual = texto.split(FIN, 1)[1] if estructura else ""
    secciones = [re.search(rf"^## {titulo}\n(.*?)(?=^## |\Z)", manual, re.M | re.S)
                 for titulo in ("Qué se observó", "Qué no se probó", "Siguiente paso")]
    manual_ok = all(m and len(m[1].strip()) >= 40 and "[COMPLETAR]" not in m[1] for m in secciones)
    huella_ok = f"| SHA-256 de los archivos evaluados | {huella()} |" in automatico
    commit = re.search(r"^\| Commit del código \| ([0-9a-f]{40}) \|$", automatico, re.M)
    commit_ok = bool(commit) and huella_ok
    secretos_ok = sin_secretos(texto)
    if confirmar_git:
        secretos_ok = secretos_ok and not comando("git", "ls-files", "--", ".env")
        if commit:
            # Admite que se confirme posteriormente el propio registro.
            cambios = comando("git", "diff", "--name-only", commit[1], "--", ".", ":(exclude)docs/registro_ejecucion.md")
            pendientes = comando("git", "status", "--porcelain", "--untracked-files=all", "--",
                                 ".", ":(exclude)docs/registro_ejecucion.md")
            commit_ok = commit_ok and not cambios and not pendientes
    cifras = re.search(r"Escenarios: (\d+) de (\d+) cumplidos", automatico)
    pruebas = re.search(r"Pruebas automáticas: ([1-9]\d*) pasan, 0 fallan", automatico)
    filas = re.findall(r"^\| (E-\d+) \| (pasa|falla) \|$", automatico, re.M)
    coherente = bool(cifras and pruebas) and len(filas) == len(ESCENARIOS) and (
        set(filas) == {(caso.id, "pasa") for caso in ESCENARIOS}
        and tuple(map(int, cifras.groups())) == (len(filas), len(filas))
    )
    respaldo = re.findall(r"^\| ([^|]+) \| respaldo \|", automatico, re.M)
    limites = secciones[1][1].casefold() if secciones[1] else ""
    modos_ok = "| Respuesta local | simulado |" in automatico and "simulado" in limites and all(
        nombre.strip().casefold() in limites and "respaldo" in limites for nombre in respaldo
    )
    reglas = [(estructura, "zona automática"), (manual_ok, "secciones manuales"),
              (commit_ok, f"referencia al commit y huella vigente ({'huella vigente' if huella_ok else 'huella distinta'})"),
              (coherente, "resultados coherentes"), (modos_ok, "modos y límites declarados"),
              (secretos_ok, "registro sin valores con forma de credencial")]
    for numero, (ok, detalle) in enumerate(reglas, 1):
        print(f"{'PASA' if ok else 'FALLA'} REG-{numero} {detalle}")
    total = sum(ok for ok, _ in reglas)
    print(f"{total} de 6 comprobaciones cumplidas")
    return total == 6


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirmar-git", action="store_true", help="Contrasta el registro con el repositorio local")
    args = parser.parse_args()
    try:
        resultado = verificar(args.confirmar_git)
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"FALLA al verificar el registro: {type(error).__name__}") from None
    raise SystemExit(0 if resultado else 1)
