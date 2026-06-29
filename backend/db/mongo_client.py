# backend/db/mongo_client.py

import uuid
from datetime import datetime, timezone
from typing import Optional

import motor.motor_asyncio
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer
from bson import ObjectId

from backend.config import settings

# ============================================================
# CONNECTION
# ============================================================

_mongo_client = motor.motor_asyncio.AsyncIOMotorClient(settings.mongo_uri)
_db = _mongo_client[settings.mongo_db_name]
_runs_collection = _db["runs"]

async def test_connection() -> bool:
    try:
        await _mongo_client.admin.command("ping")
        return True
    except Exception as e:
        print(f"MongoDB connection failed: {e}")
        return False

# ============================================================
# EMBEDDING MODEL (loaded once at import time, reused for every call)
# ============================================================

_embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

def generate_embedding(text: str) -> list[float]:
    """Converts text into a 384-dimension vector capturing its meaning."""
    return _embedding_model.encode(text).tolist()

# ============================================================
# DATA MODEL
# ============================================================

class RunDocument(BaseModel):
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str] = None
    symbol: str
    created_at: str
    news_data: Optional[list] = None
    fundamentals_data: Optional[dict] = None
    technical_data: Optional[dict] = None
    final_brief: Optional[str] = None
    logs: list = []
    errors: list = []

# ============================================================
# SAVE / FETCH FUNCTIONS
# ============================================================

async def save_run_to_db(graph_result: dict, user_id: Optional[str] = None) -> str:
    """Takes the dict returned by market_mind_graph.ainvoke() and persists it."""
    brief_text = graph_result.get("final_brief") or ""
    embedding = generate_embedding(brief_text) if brief_text else None

    doc = RunDocument(
        run_id=graph_result.get("run_id", str(uuid.uuid4())),
        user_id=user_id,
        symbol=graph_result["symbol"],
        created_at=datetime.now(timezone.utc).isoformat(),
        news_data=graph_result.get("news_data"),
        fundamentals_data=graph_result.get("fundamentals_data"),
        technical_data=graph_result.get("technical_data"),
        final_brief=graph_result.get("final_brief"),
        logs=graph_result.get("logs", []),
        errors=graph_result.get("errors", []),
    )
    doc_dict = doc.model_dump()
    doc_dict["embedding"] = embedding

    insert_result = await _runs_collection.insert_one(doc_dict)
    return str(insert_result.inserted_id)

async def get_run_by_id(mongo_id: str, user_id: Optional[str] = None) -> Optional[dict]:
    query: dict = {"_id": ObjectId(mongo_id)}
    if user_id:
        query["user_id"] = user_id
    doc = await _runs_collection.find_one(query)
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc

async def get_recent_runs(symbol: Optional[str] = None, limit: int = 10, user_id: Optional[str] = None) -> list[dict]:
    query: dict = {}
    if symbol:
        query["symbol"] = symbol
    if user_id:
        query["user_id"] = user_id
    cursor = _runs_collection.find(query).sort("created_at", -1).limit(limit)
    docs = await cursor.to_list(length=limit)
    for doc in docs:
        doc["_id"] = str(doc["_id"])
    return docs

# ============================================================
# SEMANTIC SEARCH
# ============================================================

async def semantic_search(query_text: str, limit: int = 5) -> list[dict]:
    query_embedding = generate_embedding(query_text)

    pipeline = [
        {
            "$vectorSearch": {
                "index": "vector_index",
                "path": "embedding",
                "queryVector": query_embedding,
                "numCandidates": 100,
                "limit": limit,
            }
        },
        {
            "$project": {
                "_id": 1,
                "symbol": 1,
                "created_at": 1,
                "final_brief": 1,
                "score": {"$meta": "vectorSearchScore"},
            }
        },
    ]

    cursor = _runs_collection.aggregate(pipeline)
    results = await cursor.to_list(length=limit)
    for r in results:
        r["_id"] = str(r["_id"])
    return results

# ============================================================
# USERS
# ============================================================

_users_collection = _db["users"]

async def create_user(email: str, hashed_password: str) -> dict:
    """Inserts a new user. Raises if the email already exists (enforced by unique index)."""
    doc = {
        "email": email,
        "hashed_password": hashed_password,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    result = await _users_collection.insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return doc

async def get_user_by_email(email: str) -> Optional[dict]:
    doc = await _users_collection.find_one({"email": email})
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc

async def ensure_user_indexes():
    """Creates a unique index on email so duplicate signups fail at the database level."""
    await _users_collection.create_index("email", unique=True)