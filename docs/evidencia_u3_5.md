# Evidencia de QA sin Docker

Corrida UTC: 2026-12-13 13:37:38.

Comando: `python verificar_riesgos.py --escribir`. FastAPI se ejecutó en memoria mediante `TestClient`. La verificación bloqueó conexiones externas y creación de procesos mediante la auditoría de Python. Las únicas operaciones de socket permitidas (9) fueron el canal interno de asyncio y la comprobación local de IPv6 de urllib3. Antes de ejecutar las pruebas, comprobó que el bloqueo interceptaba ambas operaciones. Durante las comprobaciones hubo **0 intentos**. El modo fue local, con las variables de proveedores retiradas y la carga de `.env` desactivada. La prueba de fuga usó una credencial ficticia.

- Matriz: **9 de 9 escenarios**, **6/6 controles**.
- Evidencia de riesgos: **19 pruebas aprobadas**, **6/6 controles**.
- Sondas: **3 bloqueadas y 2 límites observados**.
