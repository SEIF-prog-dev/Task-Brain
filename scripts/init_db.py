"""Initialize the database and create indexes."""
import asyncio
from app.core.database import connect_db, close_db


async def main():
    await connect_db()
    print("✅ Database initialized with indexes")
    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
