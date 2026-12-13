"""Interfaz mínima para consultar la API por la red interna de Compose."""

import os

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field


app = FastAPI(title="Interfaz del asistente académico")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")


class Pregunta(BaseModel):
    pregunta: str = Field(min_length=3, max_length=500)
    session_id: str = "interfaz-demo"


@app.get("/salud")
def salud():
    return {"estado": "operativo"}


@app.get("/", response_class=HTMLResponse)
def inicio():
    return """<!doctype html><html lang="es"><meta charset="utf-8">
<title>Asistente académico ficticio</title>
<style>body{font:1rem system-ui;max-width:48rem;margin:3rem auto;padding:0 1rem}
textarea{width:100%;min-height:6rem}button{margin-top:1rem;padding:.6rem 1rem}
pre{white-space:pre-wrap;background:#f2f2f2;padding:1rem}</style>
<h1>Asistente académico ficticio</h1>
<p>Datos de demostración. Prueba: ¿Cómo cambió la tasa de aprobación entre 2024 y 2025?</p>
<form id="f"><label for="q">Pregunta</label><textarea id="q" required minlength="3" maxlength="500"></textarea>
<button>Consultar</button></form><pre id="r" aria-live="polite"></pre>
<script>document.querySelector('#f').onsubmit=async e=>{e.preventDefault();
const r=document.querySelector('#r');r.textContent='Consultando…';
try{const x=await fetch('/consulta',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({pregunta:document.querySelector('#q').value,session_id:'interfaz-demo'})});
const d=await x.json();r.textContent=x.ok?d.respuesta+'\\nFuentes: '+(d.fuentes.join(', ')||'ninguna'):
(d.mensaje||'Error de consulta');}catch{r.textContent='No se pudo conectar con la interfaz.';}};</script></html>"""


@app.post("/consulta")
def consulta(datos: Pregunta):
    try:
        with httpx.Client(timeout=30) as cliente:
            respuesta = cliente.post(f"{API_URL}/consulta", json=datos.model_dump())
    except httpx.RequestError:
        raise HTTPException(502, "La API no está disponible.") from None
    if respuesta.status_code >= 500:
        raise HTTPException(502, "La API no está disponible.")
    return JSONResponse(respuesta.json(), status_code=respuesta.status_code)
