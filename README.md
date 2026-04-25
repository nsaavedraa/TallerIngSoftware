# Calculadora — Arquitectura 3 Capas

Aplicación de calculadora de sumas con arquitectura de 3 capas, cada una en un servicio Docker independiente.

## Estructura

```
calculator/
├── docker-compose.yml
├── frontend/          ← Capa de presentación  (puerto 3000)
│   ├── Dockerfile
│   └── main.py
├── api/               ← Capa de API REST       (puerto 8000)
│   ├── Dockerfile
│   └── main.py
└── backend/           ← Capa de negocio        (puerto 9000)
    ├── Dockerfile
    └── main.py
```

## Flujo de datos

```
Usuario → Frontend :3000 → POST /sumar → API :8000 → POST /sumar → Backend :9000
                                                                        ↓
Usuario ← Frontend        ←  resultado  ←  API      ←   resultado  ← sumar(dato)
```

## Levantar el proyecto

```bash
docker compose up --build
```

Luego abrir: **http://localhost:3000**

## Endpoints disponibles

### Frontend (http://localhost:3000)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET    | /    | Interfaz web de la calculadora |
| POST   | /    | Envía expresión y muestra resultado |

### API REST (http://localhost:8000)
| Método | Ruta    | Body                     | Descripción |
|--------|---------|--------------------------|-------------|
| POST   | /sumar  | `{"dato": "1+2+3"}`     | Suma los números |
| GET    | /health | —                        | Estado del servicio |
| GET    | /docs   | —                        | Swagger UI automático |

### Backend (http://localhost:9000)
| Método | Ruta    | Body                     | Descripción |
|--------|---------|--------------------------|-------------|
| POST   | /sumar  | `{"dato": "1+2+3"}`     | Lógica de suma |
| GET    | /health | —                        | Estado del servicio |

## Ejemplo de uso con curl

```bash
# Llamar directo al API
curl -X POST http://localhost:8000/sumar \
  -H "Content-Type: application/json" \
  -d '{"dato": "10+20+5.5"}'

# Respuesta:
# {"resultado": 35.5, "expresion": "10+20+5.5", "numeros": [10.0, 20.0, 5.5]}
```

## Detener los servicios

```bash
docker compose down
```
