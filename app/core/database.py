from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings

client: AsyncIOMotorClient = None
db: AsyncIOMotorDatabase = None


async def connect_db():
    global client, db
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]
    await create_indexes()
    print(f"✅ Connected to MongoDB: {settings.DATABASE_NAME}")


async def close_db():
    global client
    if client:
        client.close()
        print("🔌 MongoDB connection closed")


async def create_indexes():
    await db.users.create_index("email", unique=True)
    await db.workspaces.create_index("slug", unique=True)
    await db.workspaces.create_index([("owner_user_id", 1), ("created_at", -1)])
    await db.workspace_members.create_index([("workspace_id", 1), ("user_id", 1)], unique=True)
    await db.workspace_members.create_index([("workspace_id", 1), ("role", 1), ("status", 1)])
    await db.workspace_members.create_index([("user_id", 1), ("status", 1)])
    await db.spaces.create_index([("workspace_id", 1), ("order", 1)])
    await db.lists.create_index([("workspace_id", 1), ("space_id", 1), ("order", 1)])
    await db.tasks.create_index([("workspace_id", 1), ("list_id", 1), ("is_deleted", 1), ("position", 1)])
    await db.tasks.create_index([("workspace_id", 1), ("status.key", 1), ("is_deleted", 1), ("updated_at", -1)])
    await db.tasks.create_index([("workspace_id", 1), ("assignees", 1), ("is_deleted", 1), ("updated_at", -1)])
    await db.tasks.create_index([("workspace_id", 1), ("due_date", 1), ("is_deleted", 1)])
    await db.tasks.create_index([("workspace_id", 1), ("parent_task_id", 1), ("is_deleted", 1)])
    await db.comments.create_index([("workspace_id", 1), ("task_id", 1), ("is_deleted", 1), ("created_at", 1)])
    await db.comments.create_index([("workspace_id", 1), ("mentions", 1), ("created_at", -1)])
    await db.notifications.create_index([("workspace_id", 1), ("owner_user_id", 1), ("is_read", 1), ("created_at", -1)])
    await db.events.create_index([("workspace_id", 1), ("created_at", -1)])
    await db.favourites.create_index([("workspace_id", 1), ("user_id", 1), ("entity_type", 1), ("entity_id", 1)], unique=True)
    await db.tasks.create_index([("title", "text"), ("description", "text"), ("tags", "text")])


def get_db() -> AsyncIOMotorDatabase:
    return db