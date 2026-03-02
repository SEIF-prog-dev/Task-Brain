"""Seed the database with mock data."""
import asyncio
from app.core.database import connect_db, close_db
from app.services.mock_data import generate_mock_data


async def main():
    await connect_db()
    result = await generate_mock_data()
    print("✅ Mock data seeded:")
    for k, v in result.items():
        print(f"  {k}: {v}")
    await close_db()


if __name__ == "__main__":
    asyncio.run(main())

#Hello