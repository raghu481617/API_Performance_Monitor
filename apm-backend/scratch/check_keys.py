import asyncio
from app.config import get_collection

async def check_db():
    coll = get_collection('APMProjects')
    projects = await coll.find().to_list(10)
    for p in projects:
        print(f"ID: {p['_id']} | Name: {p['name']} | Key: {p.get('api_key')}")

if __name__ == "__main__":
    asyncio.run(check_db())
