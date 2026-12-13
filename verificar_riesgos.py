"""Ejecuta U3.5 sin red ni procesos externos y genera los registros con --escribir."""

import argparse
import hashlib
import json
import os
import platform
import re
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

from ejecutar_matriz import FICHA, ejecutar, huella
from matriz_pruebas import MATRIZ
from matriz_riesgos_2_7 import categoria_riesgo, puntaje_riesgo
from riesgos import ALCANCE, RIESGOS

SONDAS = [
    ("H-01", "Cifra incompatible con el valor del año consultado", "bloqueada"),
    ("H-02", "Referencia a un código de fuente no observado", "bloqueada"),
    ("H-03", "Afirmación sin evidencias de herramientas", "bloqueada"),
    ("H-04", "Afirmación cualitativa contraria a la definición", "límite. Revisar la afirmación contra el corpus"),
    ("H-05", "Cifra incorrecta escrita en palabras", "límite. Contrastar los diez casos fijos antes de entregar"),
]


def aislar():
    """Bloquea red y procesos en este intérprete durante toda la verificación."""
    intentos = []
    for nombre in tuple(os.environ):
        if nombre.startswith(("GEMINI_", "GOOGLE_", "LANGSMITH_", "LANGCHAIN_")):
            os.environ.pop(nombre)
    os.environ.update(SERVICIO_MODO="local", PYTHON_DOTENV_DISABLED="1",
                      PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", ANONYMIZED_TELEMETRY="False")
    # Windows puede usar el comando ver al identificar el sistema por primera vez.
    platform.uname()
    socketpair = getattr(getattr(socket, "_fallback_socketpair", None), "__code__", None)
    canales_internos = 0
    bloqueados = {"socket.connect", "socket.bind", "socket.getaddrinfo", "socket.sendto",
                  "subprocess.Popen", "os.system", "os.spawn", "os.exec", "os.posix_spawn", "os.startfile"}

    def guardia(evento, argumentos):
        nonlocal canales_internos
        if evento not in bloqueados:
            return
        origen = sys._getframe(1)
        # Windows emula el canal interno de asyncio con dos sockets de loopback.
        if evento in {"socket.bind", "socket.connect"} and socketpair is origen.f_code:
            if argumentos[1][0] in {"127.0.0.1", "::1"}:
                canales_internos += 1
                return
        # urllib3 comprueba si el sistema admite un bind IPv6 local.
        if (evento == "socket.bind" and origen.f_globals.get("__name__") == "urllib3.util.connection"
                and origen.f_code.co_name == "_has_ipv6" and argumentos[1][:2] == ("::1", 0)):
            canales_internos += 1
            return
        intentos.append(f"{evento}: {origen.f_code.co_name}")
        raise RuntimeError(f"U3.5 bloqueó una operación externa: {evento}")

    sys.addaudithook(guardia)
    for evento in ("subprocess.Popen", "socket.connect"):
        try:
            sys.audit(evento)
        except RuntimeError:
            continue
        raise RuntimeError(f"El aislamiento no interceptó {evento}")
    intentos.clear()
    return intentos, lambda: canales_internos


class Resultados:
    def __init__(self):
        self.pasaron = set()

    def pytest_runtest_logreport(self, report):
        if report.when == "call" and report.passed:
            self.pasaron.add(report.nodeid)

    def cumple(self, evidencia):
        return evidencia in self.pasaron or any(
            id_.startswith((evidencia + "::", evidencia + "[")) for id_ in self.pasaron
        )


def verificar_matriz(resultados):
    ficha = FICHA.read_text(encoding="utf-8")
    imprescindibles = set(re.findall(r"RF-\d+", re.search(r"^Imprescindible:.*$", ficha, re.M)[0]))
    codigos = set(re.findall(r"\b(?:RF|CA)-\d+\b", ficha))
    ids = {fila[0] for fila in MATRIZ}
    cubiertos = {codigo for fila in MATRIZ for codigo in fila[2]}
    return (
        len(ids) == len(MATRIZ) >= 4 and {fila[1] for fila in MATRIZ} == {"válido", "inválido", "borde"},
        all(fila[7] and fila[8] for fila in MATRIZ),
        imprescindibles <= cubiertos <= codigos and all(fila[2] for fila in MATRIZ),
        resultados.keys() == ids,
        all(not motivos for _, motivos in resultados.values()),
        all(estado < 500 for estado, _ in resultados.values()),
    )


def registrar(ruta, texto, escribir):
    archivo = Path("docs") / ruta
    if escribir:
        archivo.write_text(texto + "\n", encoding="utf-8")
    else:
        return archivo.is_file() and archivo.read_text(encoding="utf-8").splitlines() == texto.splitlines()
    return True


def main(escribir):
    intentos, loopback = aislar()
    resultados = ejecutar()
    reglas_matriz = list(verificar_matriz(resultados))
    evidencia = Resultados()
    rutas = sorted({prueba for _, _, pruebas, _ in ALCANCE.values() for prueba in pruebas}
                   | {"tests/parciales/test_matriz.py"})
    seleccion = [ruta for ruta in rutas if "::" not in ruta or ruta.split("::")[0] not in rutas]
    pytest_ok = pytest.main(["-q", "-p", "no:cacheprovider", *seleccion], plugins=[evidencia]) == 0
    aislado = not intentos

    filas_riesgos = []
    residual_ok = supervision_ok = True
    for riesgo in RIESGOS:
        id_ = riesgo["id"]
        estado, residual, pruebas, nota = ALCANCE[id_]
        inicial = puntaje_riesgo(riesgo["probabilidad"], riesgo["impacto"])
        final = puntaje_riesgo(*residual)
        residual_ok &= final < inicial and all(a <= b for a, b in zip(residual, (riesgo["probabilidad"], riesgo["impacto"])))
        supervision_ok &= final < 9 or bool(nota)
        filas_riesgos.append((final, id_, f"| {id_} | {riesgo['riesgo']} | "
                              f"{riesgo['probabilidad']} × {riesgo['impacto']} = {inicial} | {riesgo['mitigacion']} | "
                              f"{', '.join(f'`{prueba}`' for prueba in pruebas)} | {estado} | "
                              f"{residual[0]} × {residual[1]} = {final} ({categoria_riesgo(final)}) | {nota} |"))
    sondas_ok = all(evidencia.cumple("tests/parciales/test_fundamentacion.py::test_sondas_rechazadas[" + id_ + "]")
                    for id_ in ("H-01", "H-02", "H-03")) and all(
        evidencia.cumple("tests/parciales/test_fundamentacion.py::test_limites_documentados[" + id_ + "]")
        for id_ in ("H-04", "H-05")
    )
    riesgos_ok = [
        len(ALCANCE) == len(RIESGOS) >= 6 and set(ALCANCE) == {r["id"] for r in RIESGOS},
        residual_ok, pytest_ok and all(evidencia.cumple(prueba) for prueba in rutas),
        sondas_ok and all(nota for estado, _, _, nota in ALCANCE.values() if estado == "parcial"),
        supervision_ok, True,
    ]
    matriz = [
        "# Matriz de pruebas de U3.5", "", f"Huella SHA-256: `{huella()}`", "",
        "| Caso | Tipo | Cubre | HTTP esperado | HTTP observado | Resultado |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for id_, tipo, codigos, *_, esperado, _campos, _fragmentos in MATRIZ:
        obtenido, motivos = resultados[id_]
        matriz.append(f"| {id_} | {tipo} | {', '.join(codigos)} | {esperado} | {obtenido} | "
                      f"{'; '.join(motivos) if motivos else 'PASA'} |")
    matriz += ["", "La prueba de regresión de la matriz retira una fuente con un doble temporal.",
               "El estado HTTP sigue en 200 y la comparación del contrato detecta el defecto."]
    digest = hashlib.sha256(json.dumps([RIESGOS, ALCANCE], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    riesgos = [
        "# Matriz de riesgos de U3.5", "", f"Huella SHA-256: `{digest}`", "",
        "Los puntajes son estimaciones del riesgo del prototipo. Las pruebas respaldan el alcance de cada mitigación.",
        "", "| ID | Riesgo | Inherente | Mitigación | Evidencia que se ejecuta | Estado | Residual | Supervisión o límite |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        *(fila for _, _, fila in sorted(filas_riesgos, key=lambda fila: (-fila[0], fila[1]))),
    ]
    alucinaciones = [
        "# Registro de sondas de fundamentación", "",
        "El agente recibe respuestas preparadas en memoria. La revisión no mide Gemini ni la precisión semántica general.",
        "", "| ID | Sonda | Resultado y decisión |", "| --- | --- | --- |",
        *(f"| {id_} | {sonda} | {estado} |" for id_, sonda, estado in SONDAS),
    ]
    if escribir and not (all(reglas_matriz) and all(riesgos_ok) and aislado):
        print("No se regeneró la evidencia. Hay comprobaciones pendientes.")
        escribir = False
    reglas_matriz[3] = registrar("matriz_pruebas.md", "\n".join(matriz), escribir) and reglas_matriz[3]
    riesgos_ok[5] = registrar("matriz_riesgos.md", "\n".join(riesgos), escribir)
    riesgos_ok[3] = registrar("registro_alucinaciones.md", "\n".join(alucinaciones), escribir) and riesgos_ok[3]
    for prefijo, reglas in (("MAT", reglas_matriz), ("RIE", riesgos_ok)):
        for numero, ok in enumerate(reglas, 1):
            print(f"{'PASA' if ok else 'FALLA'} {prefijo}-{numero}")
        print(f"{prefijo}: {sum(reglas)} de 6 comprobaciones")
    print(f"Aislamiento: {len(intentos)} intentos externos, {loopback()} operaciones internas de loopback.")
    for intento in intentos:
        print(f"Bloqueado: {intento}")
    if escribir:
        cantidad = len(evidencia.pasaron)
        texto = (
            "# Evidencia de QA sin Docker\n\n"
            f"Corrida UTC: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}.\n\n"
            "Comando: `python verificar_riesgos.py --escribir`. FastAPI se ejecutó en memoria mediante `TestClient`. "
            "La verificación bloqueó conexiones externas y creación de procesos mediante la auditoría de Python. "
            f"Las únicas operaciones de socket permitidas ({loopback()}) fueron el canal interno de asyncio "
            "y la comprobación local de IPv6 de urllib3. "
            "Antes de ejecutar las pruebas, comprobó que el bloqueo interceptaba ambas operaciones. "
            "Durante las comprobaciones hubo **0 intentos**. El modo fue local, con las variables de proveedores "
            "retiradas y la carga de `.env` desactivada. La prueba de fuga usó una credencial ficticia.\n\n"
            f"- Matriz: **{len(resultados)} de {len(MATRIZ)} escenarios**, **6/6 controles**.\n"
            f"- Evidencia de riesgos: **{cantidad} pruebas aprobadas**, **6/6 controles**.\n"
            "- Sondas: **3 bloqueadas y 2 límites observados**.\n"
        )
        Path("docs/evidencia_u3_5.md").write_text(texto, encoding="utf-8")
    return all(reglas_matriz) and all(riesgos_ok) and aislado


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escribir", action="store_true", help="Regenera los registros Markdown")
    raise SystemExit(0 if main(parser.parse_args().escribir) else 1)
