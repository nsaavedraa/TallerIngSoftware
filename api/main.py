import os
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

app = FastAPI(title="API Gateway", version="1.0.0")

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:9000")
MAX_INPUT_LENGTH = 500


class SumarRequest(BaseModel):
    dato: str

    @field_validator("dato")
    @classmethod
    def validar_dato(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("El campo 'dato' no puede estar vacío")
        if len(v) > MAX_INPUT_LENGTH:
            raise ValueError(f"La expresión no puede superar {MAX_INPUT_LENGTH} caracteres")
        return v


class SumarResponse(BaseModel):
    resultado: float
    expresion: str
    numeros: list[float]


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor"},
    )


@app.get("/health")
def health():
    return {"status": "ok", "service": "api"}


@app.post("/sumar", response_model=SumarResponse)
async def sumar(body: SumarRequest):
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(
                f"{BACKEND_URL}/sumar",
                json={"dato": body.dato},
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            try:
                detail = e.response.json().get("detail", "Error del backend")
            except Exception:
                detail = f"Error del backend: {e.response.status_code}"
            raise HTTPException(status_code=e.response.status_code, detail=detail)
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail="El backend tardó demasiado en responder")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="El servicio de cálculo no está disponible")
