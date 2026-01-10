import os
import json
import asyncio
from datetime import datetime
import motor.motor_asyncio
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/yoga_app")
LOGS_FILE = "local_logs.json"

class JSONLogHandler:
    """A simple file-based logger to replace MongoDB when it's not running."""
    def __init__(self, filename):
        self.filename = filename
        if not os.path.exists(self.filename):
            with open(self.filename, 'w') as f:
                json.dump([], f)

    async def insert_one(self, document):
        # Simulate async insert
        try:
            # Convert datetime to str for JSON serialization
            if "timestamp" in document and isinstance(document["timestamp"], datetime):
                document["timestamp"] = document["timestamp"].isoformat()
            
            async with asyncio.Lock():
                with open(self.filename, 'r+') as f:
                    try:
                        data = json.load(f)
                    except json.JSONDecodeError:
                        data = []
                    
                    data.append(document)
                    f.seek(0)
                    json.dump(data, f, indent=2)
                    f.truncate()
            return True
        except Exception as e:
            print(f"JSON Log Error: {e}")
            return False

    def find(self):
        return self

    def sort(self, key, direction):
        return self

    def limit(self, n):
        self._limit_n = n
        return self

    async def to_list(self, length=None):
        try:
            with open(self.filename, 'r') as f:
                data = json.load(f)
            # Sort by timestamp (assuming ISO strings)
            data.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return data[:length] if length else data
        except Exception:
            return []

# Global client
try:
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    # Check connection (this is lazy in Motor, so we might not know until we try)
except:
    client = None

async def get_logs_collection():
    """Returns a Mongo Collection or a JSON File Handler if Mongo is down."""
    try:
        # Quick check if mongo is really up
        await client.server_info()
        return client.get_database().logs
    except:
        print("⚠️ MongoDB not found. Using local 'logs.json' for storage.")
        return JSONLogHandler(LOGS_FILE)
