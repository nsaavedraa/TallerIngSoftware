import math
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

app = FastAPI(title="Backend Service", version="1.0.0")

MAX_INPUT_LENGTH = 500
MAX_OPERANDS = 100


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


def sumar(dato: str) -> dict:
    partes = [p.strip() for p in dato.split("+")]

    if len(partes) > MAX_OPERANDS:
        raise HTTPException(
            status_code=400,
            detail=f"La expresión no puede tener más de {MAX_OPERANDS} operandos",
        )

    numeros = []
    for parte in partes:
        if parte == "":
            raise HTTPException(
                status_code=400,
                detail="La expresión contiene un operador '+' mal ubicado",
            )
        try:
            n = float(parte)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"'{parte}' no es un número válido",
            )
        if math.isnan(n) or math.isinf(n):
            raise HTTPException(
                status_code=400,
                detail=f"'{parte}' no es un valor permitido (NaN o Infinito)",
            )
        numeros.append(n)

    return {
        "resultado": sum(numeros),
        "expresion": dato,
        "numeros": numeros,
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "backend"}


@app.post("/sumar", response_model=SumarResponse)
def endpoint_sumar(body: SumarRequest):
    return sumar(body.dato)
