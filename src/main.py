import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from producer import publish_corrida
from database.mongo_client import get_collection
from dotenv import load_dotenv
import asyncio

load_dotenv()

app = FastAPI(title="TransFlow - API")

class Passageiro(BaseModel):
    nome: str
    telefone: str

class Motorista(BaseModel):
    nome: str
    nota: float

class Corrida(BaseModel):
    id_corrida: str
    passageiro: Passageiro
    motorista: Motorista
    origem: str
    destino: str
    valor_corrida: float
    forma_pagamento: str

@app.post("/corridas", status_code=201)
async def criar_corrida(corrida: Corrida):
    # Publish an event to the broker. Consumer will persist and update balances.
    await publish_corrida(corrida.dict())
    return {"status":"published", "id_corrida": corrida.id_corrida}

@app.get("/corridas", response_model=List[Corrida])
async def listar_corridas():
    coll = get_collection()
    docs = await coll.find().to_list(length=100)
    return docs

@app.get("/corridas/{forma_pagamento}", response_model=List[Corrida])
async def filtrar_corridas(forma_pagamento: str):
    coll = get_collection()
    docs = await coll.find({"forma_pagamento": forma_pagamento}).to_list(length=100)
    return docs

from database.redis_client import get_redis
from fastapi.responses import JSONResponse

@app.get("/saldo/{motorista}")
async def get_saldo(motorista: str):
    redis = get_redis()
    key = f"saldo:{motorista.lower()}"
    val = await redis.get(key)
    if val is None:
        return JSONResponse(content={"motorista": motorista, "saldo": 0.0})
    # redis returns bytes if decode_responses=False
    if isinstance(val, (bytes, bytearray)):
        val = val.decode()
    return {"motorista": motorista, "saldo": float(val)}
