
import asyncio
from database import get_logs_collection

async def show_logs():
    try:
        # Now we await this because it checks connection
        logs_collection = await get_logs_collection()
        
        print("\nUsing Storage:", "MongoDB" if not hasattr(logs_collection, 'filename') else "Local JSON File")
        
        # Fetch last 5 logs, sorted by timestamp descending
        cursor = logs_collection.find().sort("timestamp", -1).limit(5)
        
        logs = await cursor.to_list(length=5)
        
        print(f"\n--- Found {len(logs)} Recent Logs in Database ---\n")
        
        for log in logs:
            print(f"Time: {log.get('timestamp')}")
            print(f"Query: {log.get('query')}")
            print(f"Response: {log.get('response')[:100]}...") # Truncate long responses
            print(f"Safety Flag: {log.get('safety_flag')}")
            print("-" * 30)
            
    except Exception as e:
        print(f"Error connecting to DB: {e}")

if __name__ == "__main__":
    asyncio.run(show_logs())
