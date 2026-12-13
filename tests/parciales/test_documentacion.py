from pathlib import Path

from generar_api_md import generar
from verificar_decisiones import verificar as verificar_decisiones
from verificar_readme import verificar as verificar_readme


def leer(ruta):
    return Path(ruta).read_text(encoding="utf-8")


def test_referencia_fuerza_modo_local_y_ejemplos_de_error(monkeypatch):
    monkeypatch.setenv("SERVICIO_MODO", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "credencial-sintetica-no-valida")
    texto = generar()
    assert '"modo": "local"' in texto
    assert '"estado": "sin_evidencia"' in texto
    assert '"codigo": "servicio_no_disponible"' in texto
    assert '"codigo": "error_interno"' in texto
    assert "credencial-sintetica-no-valida" not in texto


def test_readme_detecta_un_puerto_ausente_y_un_enlace_roto():
    texto = leer("README.md").replace(":8080", ":8888").replace("docs/api.md", "docs/api-renombrada.md")
    reglas = verificar_readme(texto)
    assert reglas[3][0] is False
    assert reglas[4][0] is False


def test_decisiones_detecta_una_limitacion_con_riesgo_inexistente():
    limites = leer("docs/limitaciones.md").replace("| R03 |", "| R99 |", 1)
    reglas = verificar_decisiones(leer("README.md"), leer("docs/decisiones.md"), limites)
    assert reglas[4][0] is False
