import os
import motor.motor_asyncio
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/yoga_app")

client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
db = client.get_database()

# Helper to get the logs collection
def get_logs_collection():
    return db.logs
