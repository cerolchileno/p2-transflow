import pytest
import asyncio
from httpx import AsyncClient
from main import app
import os
from dotenv import load_dotenv

load_dotenv()

@pytest.mark.asyncio
async def test_post_and_get_corrida(monkeypatch):
    # We'll mock the producer.publish_corrida to avoid needing RabbitMQ for unit test.
    async def fake_publish(corrida):
        return None

    import producer
    monkeypatch.setattr(producer, "publish_corrida", fake_publish)

    corrida = {
        "id_corrida": "test123",
        "passageiro": {"nome": "João", "telefone": "99999-1111"},
        "motorista": {"nome": "Carla", "nota": 4.8},
        "origem": "Centro",
        "destino": "Inoã",
        "valor_corrida": 35.50,
        "forma_pagamento": "DigitalCoin"
    }

    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.post("/corridas", json=corrida)
        assert r.status_code == 201

        r2 = await ac.get("/corridas")
        assert r2.status_code == 200
