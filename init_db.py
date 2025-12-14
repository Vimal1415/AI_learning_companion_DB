# init_db.py
import asyncio
from backend.db import init_db

async def main():
    print("📌 Creating database tables...")
    await init_db()
    print("✅ Tables created successfully!")

asyncio.run(main())
