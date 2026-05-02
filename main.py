"""
Proxy Inteligente - Generador de Pruebas Unitarias
Paradigma: Programación Orientada a Datos (DOP) con estructuras inmutables
"""

from __future__ import annotations

import time
import httpx
from datetime import datetime
from typing import NamedTuple, Optional

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# ─────────────────────────────────────────────
# ESTRUCTURAS INMUTABLES (DOP)
# ─────────────────────────────────────────────

class PeticionEntrada(NamedTuple):
    lenguaje: str
    codigo: str

class ResultadoInferencia(NamedTuple):
    exito: bool
    prueba_unitaria: Optional[str]
    error: Optional[str]
    latencia_ms: float

class LogEvento(NamedTuple):
    timestamp: str
    lenguaje: str
    latencia_ms: float
    status: str

# ─────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────

OLLAMA_URL  = "http://localhost:11434/api/generate"
MODELO = "tinyllama:latest"
TEMPERATURA = 0.1
TIMEOUT_SEG = 600

SYSTEM_PROMPT = """Generate unit tests for the given code. Output ONLY the test code, nothing else. No explanations. Just code."""

RULES (follow strictly):
1. Identify the standard testing library for the given programming language:
   - Python      → pytest or unittest
   - Java        → JUnit 5
   - JavaScript  → Jest
   - TypeScript  → Jest
   - C#          → NUnit or xUnit
   - Go          → testing (built-in)
   - Ruby        → RSpec
   - PHP         → PHPUnit
   - Kotlin      → JUnit 5 + Kotlin test
   - Swift       → XCTest
   - Rust        → built-in #[cfg(test)]
   - For any other language, use its most common standard testing framework.

2. Generate ONLY the unit test code. No explanations, no greetings, no prose, no markdown fences.
3. The test must cover: happy path, edge cases (null/empty/zero), and at least one error/exception case.
4. Use descriptive test method names.
5. Output raw code only — the first character must be part of the code itself.
"""

# ─────────────────────────────────────────────
# APP
# ─────────────────────────────────────────────

app = FastAPI(title="Proxy Inteligente - Unit Test Generator")

# ─────────────────────────────────────────────
# MODELO DE ENTRADA
# ─────────────────────────────────────────────

class CuerpoRequest(BaseModel):
    lenguaje: str
    codigo: str

# ─────────────────────────────────────────────
# FUNCIONES PURAS (DOP)
# ─────────────────────────────────────────────

def validar_entrada(body: CuerpoRequest) -> Optional[str]:
    if not body.lenguaje or not body.lenguaje.strip():
        return "El campo 'lenguaje' no puede estar vacío."
    if not body.codigo or not body.codigo.strip():
        return "El campo 'codigo' no puede estar vacío."
    return None


def construir_prompt(peticion: PeticionEntrada) -> str:
    return (
        f"Programming language: {peticion.lenguaje}\n\n"
        f"Function code:\n{peticion.codigo}\n\n"
        f"Generate the unit tests now."
    )


def validar_salida(texto: str) -> bool:
    indicadores = [
        "def test_", "public void test", "it(", "test(", "func Test",
        "describe(", "@Test", "#[test]", "[Test]", "fun test",
        "void test", "public void", "assert"
    ]
    texto_lower = texto.lower()
    tiene_indicador = any(ind.lower() in texto_lower for ind in indicadores)
    tiene_longitud  = len(texto.strip()) > 30
    return tiene_indicador and tiene_longitud


def imprimir_log(evento: LogEvento) -> None:
    print(
        f"[{evento.timestamp}] | Lenguaje: {evento.lenguaje:<14} | "
        f"Latencia: {evento.latencia_ms:>8.1f} ms | Status: {evento.status}"
    )

# ─────────────────────────────────────────────
# LLAMADA AL MODELO
# ─────────────────────────────────────────────

async def llamar_ollama(prompt: str) -> ResultadoInferencia:
    payload = {
        "model": MODELO,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {
            "temperature": TEMPERATURA,
            "num_ctx": 4096
        }
    }

    inicio = time.time()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SEG) as client:
            respuesta = await client.post(OLLAMA_URL, json=payload)
            respuesta.raise_for_status()
            datos    = respuesta.json()
            latencia = (time.time() - inicio) * 1000
            texto    = datos.get("response", "").strip()
            return ResultadoInferencia(
                exito=True,
                prueba_unitaria=texto,
                error=None,
                latencia_ms=round(latencia, 1)
            )
    except httpx.TimeoutException:
        latencia = (time.time() - inicio) * 1000
        return ResultadoInferencia(
            exito=False,
            prueba_unitaria=None,
            error="Timeout: el modelo tardó demasiado en responder.",
            latencia_ms=round(latencia, 1)
        )
    except Exception as e:
        latencia = (time.time() - inicio) * 1000
        return ResultadoInferencia(
            exito=False,
            prueba_unitaria=None,
            error=f"Motor de inferencia no disponible: {str(e)}",
            latencia_ms=round(latencia, 1)
        )

# ─────────────────────────────────────────────
# ENDPOINT PRINCIPAL
# ─────────────────────────────────────────────

@app.post("/generate-test")
async def generar_prueba(body: CuerpoRequest):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Validación de entrada
    error_entrada = validar_entrada(body)
    if error_entrada:
        imprimir_log(LogEvento(timestamp, body.lenguaje or "N/A", 0.0, "Fallo - Entrada inválida"))
        return JSONResponse(status_code=400, content={"error": error_entrada})

    # 2. Estructuras inmutables (DOP)
    peticion = PeticionEntrada(lenguaje=body.lenguaje.strip(), codigo=body.codigo.strip())
    prompt   = construir_prompt(peticion)

    # 3. Llamar al modelo
    resultado = await llamar_ollama(prompt)

    # 4. Error del modelo → HTTP 500
    if not resultado.exito:
        imprimir_log(LogEvento(timestamp, peticion.lenguaje, resultado.latencia_ms, "Fallo - Modelo no disponible"))
        return JSONResponse(status_code=500, content={
            "error": resultado.error,
            "latencia_ms": resultado.latencia_ms
        })

    # 5. Validación de salida
    if not validar_salida(resultado.prueba_unitaria):
        imprimir_log(LogEvento(timestamp, peticion.lenguaje, resultado.latencia_ms, "Fallo - Salida incoherente"))
        return JSONResponse(status_code=500, content={
            "error": "La respuesta del modelo no contiene una estructura de prueba unitaria válida.",
            "respuesta_raw": resultado.prueba_unitaria,
            "latencia_ms": resultado.latencia_ms
        })

    # 6. Éxito
    imprimir_log(LogEvento(timestamp, peticion.lenguaje, resultado.latencia_ms, "Éxito"))
    return JSONResponse(status_code=200, content={
        "lenguaje": peticion.lenguaje,
        "prueba_unitaria": resultado.prueba_unitaria,
        "latencia_ms": resultado.latencia_ms
    })

# ─────────────────────────────────────────────
# HEALTH CHECK
# ─────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "modelo": MODELO, "temperatura": TEMPERATURA}
