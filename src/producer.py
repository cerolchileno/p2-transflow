import os
from faststream import FastStream
from faststream.rabbit import RabbitBroker
from dotenv import load_dotenv

load_dotenv()

RABBIT_HOST = os.getenv("RABBIT_HOST", "rabbitmq")
RABBIT_USER = os.getenv("RABBIT_USER", "guest")
RABBIT_PASS = os.getenv("RABBIT_PASS", "guest")
RABBIT_PORT = int(os.getenv("RABBIT_PORT", 5672))
EXCHANGE = os.getenv("RABBIT_EXCHANGE", "transflow-exchange")
QUEUE = os.getenv("RABBIT_QUEUE", "corridas-queue")

# Create a broker instance for publishing (FastStream wraps clients)
broker = RabbitBroker(host=RABBIT_HOST, port=RABBIT_PORT, login=RABBIT_USER, password=RABBIT_PASS)
app_fs = FastStream(broker)

async def publish_corrida(corrida: dict):
    # publish to topic 'corrida_finalizada'
    await broker.publish("corrida_finalizada", corrida)
