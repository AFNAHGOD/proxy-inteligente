# Proxy Inteligente - Generador de Pruebas Unitarias

Aplicación backend que actúa como proxy entre el cliente y Ollama,
transformando código fuente en pruebas unitarias usando IA.

---

## Requisitos Previos

- Python 3.10 o superior
- Ollama instalado con el modelo `gemma3:1b` (o el que tengas)
- Ollama corriendo en `http://localhost:11434`

---

## Instalación

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Verificar que Ollama está corriendo

Abre una terminal y ejecuta:

```bash
ollama serve
```

En otra terminal, verifica que tu modelo está disponible:

```bash
ollama list
```

Deberías ver `gemma3:1b` (o el nombre exacto de tu modelo).  
Si el nombre es diferente, edita `main.py` en la línea:

```python
MODELO = "gemma3:1b"   # <-- cambia aquí si tu modelo tiene otro nombre
```

### 3. Iniciar el servidor

```bash
uvicorn main:app --reload --port 8000
```

Verás en consola:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

---

## Uso

### Endpoint principal

**POST** `http://localhost:8000/generate-test`

**Body JSON:**
```json
{
  "lenguaje": "Python",
  "codigo": "def suma(a, b):\n    return a + b"
}
```

### Ejemplos con curl

**Python:**
```bash
curl -X POST http://localhost:8000/generate-test \
  -H "Content-Type: application/json" \
  -d "{\"lenguaje\": \"Python\", \"codigo\": \"def suma(a, b):\n    return a + b\"}"
```

**JavaScript:**
```bash
curl -X POST http://localhost:8000/generate-test \
  -H "Content-Type: application/json" \
  -d "{\"lenguaje\": \"JavaScript\", \"codigo\": \"function suma(a, b) { return a + b; }\"}"
```

**Java:**
```bash
curl -X POST http://localhost:8000/generate-test \
  -H "Content-Type: application/json" \
  -d "{\"lenguaje\": \"Java\", \"codigo\": \"public int suma(int a, int b) { return a + b; }\"}"
```

### Health Check
```bash
curl http://localhost:8000/health
```

---

## Documentación interactiva

Una vez corriendo el servidor, abre en tu navegador:

- Swagger UI: http://localhost:8000/docs
- ReDoc:       http://localhost:8000/redoc

---

## Estructura del Proyecto

```
proxy_inteligente/
├── main.py           # Aplicación principal (FastAPI)
├── requirements.txt  # Dependencias
└── README.md         # Este archivo
```

---

## Logs en Consola

Cada petición genera un log con el formato:

```
[2025-01-15 14:23:01] | Lenguaje: Python       | Latencia:   3421.5 ms | Status: Éxito
[2025-01-15 14:23:45] | Lenguaje: JavaScript   | Latencia:   2891.2 ms | Status: Éxito
[2025-01-15 14:24:10] | Lenguaje: Java         | Latencia:      0.0 ms | Status: Fallo - Modelo no disponible
```

---

## Parámetros Técnicos Configurados

| Parámetro    | Valor       | Justificación                                      |
|-------------|-------------|---------------------------------------------------|
| Temperatura | 0.1         | Respuestas deterministas y técnicas               |
| Context Window | 4096     | Suficiente para funciones y tests complejos       |
| Timeout     | 120 seg     | Modelos locales pueden tardar más                 |
| Modelo      | gemma3:1b   | Ligero y eficiente para generación de código      |

---

## Manejo de Errores

| Código | Causa                              |
|--------|------------------------------------|
| 400    | Body inválido o campos vacíos      |
| 500    | Modelo no disponible o timeout     |
| 500    | Respuesta del modelo incoherente   |
