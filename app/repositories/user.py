from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__("users")

    async def get_by_email(self, email: str):
        return await self.find_one({"email": email})

    async def search(self, query: str, skip: int = 0, limit: int = 20):
        filter = {
            "$or": [
                {"username": {"$regex": query, "$options": "i"}},
                {"email": {"$regex": query, "$options": "i"}},
            ]
        }
        return await self.get_many(filter, skip, limit)


user_repo = UserRepository()
