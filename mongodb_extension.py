"""
SmartOffice MongoDB Integration

SQLite = Main relational database
MongoDB = Activity, notifications, audit history and analytics
"""

import os
from datetime import datetime, timezone

from pymongo import MongoClient, DESCENDING
from dotenv import load_dotenv

load_dotenv()

_client = None
_db = None
_error = None


def get_db():
    """Connect to MongoDB only when required."""
    global _client, _db, _error

    if _db is not None:
        try:
            _client.admin.command("ping")
            return _db
        except Exception:
            _client = None
            _db = None

    uri = os.getenv("MONGO_URI", "").strip()

    if not uri:
        _error = "MONGO_URI is not configured"
        return None

    try:
        _client = MongoClient(
            uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000
        )

        _client.admin.command("ping")

        database_name = os.getenv(
            "MONGO_DB",
            "smartoffice_logs"
        )

        _db = _client[database_name]

        # Create indexes
        _db.activity_logs.create_index(
            [("created_at", DESCENDING)]
        )

        _db.activity_logs.create_index(
            [("employee_id", 1), ("created_at", DESCENDING)]
        )

        _db.notifications.create_index(
            [("employee_id", 1), ("created_at", DESCENDING)]
        )

        _db.audit_history.create_index(
            [("created_at", DESCENDING)]
        )

        _db.booking_analytics.create_index(
            [("created_at", DESCENDING)]
        )

        _db.booking_analytics.create_index(
            [("status", 1)]
        )

        _error = None
        return _db

    except Exception as exc:
        _error = str(exc)
        _client = None
        _db = None
        return None


def get_mongo_db():
    return get_db()


def mongo_status():
    database = get_db()

    return {
        "enabled": bool(os.getenv("MONGO_URI", "").strip()),
        "connected": database is not None,
        "message": (
            "MongoDB connection is healthy"
            if database is not None
            else (_error or "MongoDB connection failed")
        )
    }


def write_activity(
    employee_id=None,
    employee_name="System",
    action="EVENT",
    details="",
    ip_address=None
):
    database = get_db()

    if database is None:
        return False

    try:
        database.activity_logs.insert_one({
            "employee_id": employee_id,
            "employee_name": employee_name,
            "action": action,
            "details": details,
            "ip_address": ip_address,
            "created_at": datetime.now(timezone.utc)
        })

        return True

    except Exception as exc:
        print("Activity log error:", exc)
        return False


def write_audit(
    event_type,
    actor_id=None,
    actor_name="System",
    details=None
):
    database = get_db()

    if database is None:
        return False

    try:
        database.audit_history.insert_one({
            "event_type": event_type,
            "actor_id": actor_id,
            "actor_name": actor_name,
            "details": details or {},
            "created_at": datetime.now(timezone.utc)
        })

        return True

    except Exception as exc:
        print("Audit error:", exc)
        return False


def create_notification(
    employee_id,
    title,
    message,
    category="info"
):
    database = get_db()

    if database is None:
        return False

    try:
        database.notifications.insert_one({
            "employee_id": employee_id,
            "title": title,
            "message": message,
            "category": category,
            "read": False,
            "created_at": datetime.now(timezone.utc)
        })

        return True

    except Exception as exc:
        print("Notification error:", exc)
        return False


def write_booking_analytics(
    booking_id,
    employee_id,
    resource_type,
    resource_id,
    booking_date,
    start_time,
    end_time,
    attendees=1,
    status="CONFIRMED"
):
    database = get_db()

    if database is None:
        return False

    try:
        database.booking_analytics.insert_one({
            "booking_id": int(booking_id),
            "employee_id": int(employee_id),
            "resource_type": str(resource_type),
            "resource_id": int(resource_id),
            "booking_date": str(booking_date),
            "start_time": str(start_time),
            "end_time": str(end_time),
            "attendees": int(attendees),
            "status": str(status).upper(),
            "created_at": datetime.now(timezone.utc)
        })

        return True

    except Exception as exc:
        print("Booking analytics error:", exc)
        return False


def recent_activity(limit=100):
    database = get_db()

    if database is None:
        return []

    return list(
        database.activity_logs.find(
            {},
            {"_id": 0}
        ).sort(
            "created_at",
            DESCENDING
        ).limit(max(1, int(limit)))
    )


def recent_notifications(employee_id, limit=20):
    database = get_db()

    if database is None:
        return []

    return list(
        database.notifications.find(
            {"employee_id": employee_id},
            {"_id": 0}
        ).sort(
            "created_at",
            DESCENDING
        ).limit(max(1, int(limit)))
    )


def recent_audits(limit=50):
    database = get_db()

    if database is None:
        return []

    return list(
        database.audit_history.find(
            {},
            {"_id": 0}
        ).sort(
            "created_at",
            DESCENDING
        ).limit(max(1, int(limit)))
    )


def recent_booking_analytics(limit=50):
    database = get_db()

    if database is None:
        return []

    return list(
        database.booking_analytics.find(
            {},
            {"_id": 0}
        ).sort(
            "created_at",
            DESCENDING
        ).limit(max(1, int(limit)))
    )


def analytics_summary():
    database = get_db()

    empty_summary = {
        "events": 0,
        "notifications": 0,
        "audits": 0,
        "bookings": 0,
        "confirmed": 0,
        "cancelled": 0,
        "completed": 0,
        "other_status": 0,
        "desk_bookings": 0,
        "room_bookings": 0
    }

    if database is None:
        return empty_summary

    booking_status = {
        str(row["_id"] or "UNKNOWN").upper(): row["count"]
        for row in database.booking_analytics.aggregate([
            {
                "$group": {
                    "_id": "$status",
                    "count": {"$sum": 1}
                }
            }
        ])
    }

    resource_types = {
        str(row["_id"] or "").lower(): row["count"]
        for row in database.booking_analytics.aggregate([
            {
                "$group": {
                    "_id": "$resource_type",
                    "count": {"$sum": 1}
                }
            }
        ])
    }

    return {
        "events": database.activity_logs.count_documents({}),
        "notifications": database.notifications.count_documents({}),
        "audits": database.audit_history.count_documents({}),
        "bookings": database.booking_analytics.count_documents({}),

        "confirmed": booking_status.get("CONFIRMED", 0),
        "cancelled": booking_status.get("CANCELLED", 0),
        "completed": booking_status.get("COMPLETED", 0),

        "other_status": sum(
            count
            for status, count in booking_status.items()
            if status not in [
                "CONFIRMED",
                "CANCELLED",
                "COMPLETED"
            ]
        ),

        "desk_bookings": sum(
            count
            for name, count in resource_types.items()
            if "desk" in name
        ),

        "room_bookings": sum(
            count
            for name, count in resource_types.items()
            if "room" in name
        )
    }


# Backward-compatible helper functions

def log_activity(data):
    database = get_db()

    if database is None:
        return False

    try:
        data = dict(data)
        data.setdefault("created_at", datetime.now(timezone.utc))
        database.activity_logs.insert_one(data)
        return True

    except Exception as exc:
        print("Activity log error:", exc)
        return False


def log_booking(data):
    database = get_db()

    if database is None:
        return False

    try:
        data = dict(data)
        data.setdefault("created_at", datetime.now(timezone.utc))
        database.booking_analytics.insert_one(data)
        return True

    except Exception as exc:
        print("Booking log error:", exc)
        return False


def log_notification(data):
    database = get_db()

    if database is None:
        return False

    try:
        data = dict(data)
        data.setdefault("created_at", datetime.now(timezone.utc))
        database.notifications.insert_one(data)
        return True

    except Exception as exc:
        print("Notification log error:", exc)
        return False


def log_audit(data):
    database = get_db()

    if database is None:
        return False

    try:
        data = dict(data)
        data.setdefault("created_at", datetime.now(timezone.utc))
        database.audit_history.insert_one(data)
        return True

    except Exception as exc:
        print("Audit log error:", exc)
        return False