from datetime import datetime, timezone
from bson import ObjectId
from models.user import db

history_collection = db.analysis_history


def save_history(user_id, event_type, project_name, title, payload, summary="", event_id=None):
    document = {
        "user_id": str(user_id),
        "type": event_type,
        "project_name": project_name or "Untitled project",
        "title": title or event_type.replace("_", " ").title(),
        "summary": summary or "",
        "payload": payload,
        "updated_at": datetime.now(timezone.utc),
    }
    if event_id:
        document["event_id"] = event_id
        history_collection.update_one(
            {"user_id": str(user_id), "event_id": event_id},
            {"$set": document, "$setOnInsert": {"created_at": datetime.now(timezone.utc)}},
            upsert=True,
        )
        item = history_collection.find_one({"user_id": str(user_id), "event_id": event_id})
    else:
        document["created_at"] = datetime.now(timezone.utc)
        result = history_collection.insert_one(document)
        item = history_collection.find_one({"_id": result.inserted_id})
    return str(item["_id"])


def serialize_history(item, include_payload=False):
    result = {
        "id": str(item["_id"]),
        "type": item.get("type", "activity"),
        "project_name": item.get("project_name", "Untitled project"),
        "title": item.get("title", "Activity"),
        "summary": item.get("summary", ""),
        "created_at": item.get("created_at", item.get("updated_at")).isoformat() if item.get("created_at", item.get("updated_at")) else None,
        "updated_at": item.get("updated_at").isoformat() if item.get("updated_at") else None,
    }
    if include_payload:
        result["payload"] = item.get("payload", {})
    return result


def get_history_item(user_id, item_id):
    try:
        return history_collection.find_one({"_id": ObjectId(item_id), "user_id": str(user_id)})
    except Exception:
        return None
