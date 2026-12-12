from typing import Optional
from bson import ObjectId
from bson.errors import InvalidId
from app.database import posts_collection


def serialize(doc: dict) -> dict:
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "content": doc["content"],
        "image": doc.get("image") or doc.get("images"),  # images = الداتا القديمة
        "file": doc.get("file"),
    }


def to_object_id(post_id: str) -> Optional[ObjectId]:
    try:
        return ObjectId(post_id)
    except (InvalidId, TypeError):
        return None


async def create_post(data: dict) -> dict:
    result = await posts_collection.insert_one(data)
    doc = await posts_collection.find_one({"_id": result.inserted_id})
    return serialize(doc)


async def get_posts(skip: int = 0, limit: int = 100) -> list:
    cursor = posts_collection.find().skip(skip).limit(limit)
    return [serialize(doc) async for doc in cursor]


async def get_post(post_id: str) -> Optional[dict]:
    oid = to_object_id(post_id)
    if oid is None:
        return None
    doc = await posts_collection.find_one({"_id": oid})
    return serialize(doc) if doc else None


async def update_post(post_id: str, data: dict) -> Optional[dict]:
    oid = to_object_id(post_id)
    if oid is None:
        return None
    if data:
        await posts_collection.update_one({"_id": oid}, {"$set": data})
    doc = await posts_collection.find_one({"_id": oid})
    return serialize(doc) if doc else None


async def delete_post(post_id: str) -> bool:
    oid = to_object_id(post_id)
    if oid is None:
        return False
    result = await posts_collection.delete_one({"_id": oid})
    return result.deleted_count == 1