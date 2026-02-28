"""Standalone script to create MongoDB indexes."""
import asyncio
from app.core.database import connect_db, create_indexes, close_db


async def main():
    await connect_db()
    await create_indexes()
    print("✅ All indexes created")
    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
