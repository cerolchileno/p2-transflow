import os
import asyncio
from faststream import FastStream
from faststream.rabbit import RabbitBroker
from dotenv import load_dotenv
from database.mongo_client import get_collection
from database.redis_client import get_redis
from typing import Dict

load_dotenv()

RABBIT_HOST = os.getenv("RABBIT_HOST", "rabbitmq")
RABBIT_USER = os.getenv("RABBIT_USER", "guest")
RABBIT_PASS = os.getenv("RABBIT_PASS", "guest")
RABBIT_PORT = int(os.getenv("RABBIT_PORT", 5672))

broker = RabbitBroker(host=RABBIT_HOST, port=RABBIT_PORT, login=RABBIT_USER, password=RABBIT_PASS)
app = FastStream(broker)

@broker.subscriber("corrida_finalizada")
async def corrida_finalizada_handler(message: Dict, logger):
    # message is the corrida dict
    coll = get_collection()
    redis = get_redis()
    motorista = message.get("motorista", {}).get("nome")
    valor = float(message.get("valor_corrida", 0.0))

    # Atomic update of balance using WATCH / MULTI / EXEC via redis.asyncio pipeline
    key = f"saldo:{motorista.lower()}"

    # Ensure key exists
    # Use optimistic transaction
    async with redis.pipeline() as pipe:
        while True:
            try:
                await pipe.watch(key)
                current = await redis.get(key)
                if current is None:
                    current_val = 0.0
                else:
                    current_val = float(current.decode() if isinstance(current, (bytes, bytearray)) else current)
                new = current_val + valor
                pipe.multi()
                await pipe.set(key, str(new))
                await pipe.execute()
                break
            except Exception as exc:
                # Retry on transaction failure
                logger.warning("Transaction failed, retrying: %s", exc)
                await asyncio.sleep(0.1)

    # Insert into MongoDB (upsert by id_corrida)
    await coll.update_one({"id_corrida": message["id_corrida"]}, {"$set": message}, upsert=True)
    logger.info("Processed corrida %s - credited %s to %s", message.get("id_corrida"), valor, motorista)

if __name__ == '__main__':
    # Run consumer standalone
    app.run()
