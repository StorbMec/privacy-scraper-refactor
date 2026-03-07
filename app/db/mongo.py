from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from app.core.logger import logger


class MongoDB:
    client: AsyncIOMotorClient = None

    def connect(self):
        self.client = AsyncIOMotorClient(settings.MONGODB_URI)
        logger.info("MongoDB conectado")

    def disconnect(self):
        if self.client:
            self.client.close()
            logger.info("MongoDB desconectado")

    def get_db(self):
        return self.client[settings.MONGODB_DB]


mongodb = MongoDB()