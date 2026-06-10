import os
import sys
import uuid
from datetime import datetime
import pymongo
from bson.objectid import ObjectId
from bson.errors import InvalidId
from dotenv import load_dotenv

# Ensure the backend directory is in the import path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/chatbot_db")

# In-Memory Database Stores (Fallback when MongoDB is offline)
USE_IN_MEMORY_FALLBACK = False
MOCK_USERS = {}      # user_id -> user_doc
MOCK_ORDERS = {
    "ORD12345": {"order_id": "ORD12345", "status": "In Transit", "customer_name": "John Doe"},
    "ORD23456": {"order_id": "ORD23456", "status": "Processing", "customer_name": "Jane Smith"},
    "ORD34567": {"order_id": "ORD34567", "status": "Delivered", "customer_name": "Robert Johnson"},
    "ORD55555": {"order_id": "ORD55555", "status": "Shipped", "customer_name": "Alice Brown"},
}
MOCK_COMPLAINTS = []
MOCK_ESCALATIONS = []
MOCK_CHATS = {}      # user_id -> list of messages

# Initialize MongoDB client
try:
    # Set a short 2-second connection timeout so it falls back quickly if local MongoDB is offline
    client = pymongo.MongoClient(MONGODB_URI, serverSelectionTimeoutMS=2000)
    # Ping the server to test connection immediately
    client.admin.command('ping')
    
    # Get database from URI if specified, else use default "chatbot_db"
    try:
        db = client.get_default_database()
    except Exception:
        db = client["chatbot_db"]
        
    USE_IN_MEMORY_FALLBACK = False
    print("Database: Connected to MongoDB successfully.")
except Exception as e:
    print(f"Database connection error: {e}")
    print(">>> [FALLBACK] Operating in in-memory mock database mode for local testing. <<<")
    client = None
    db = None
    USE_IN_MEMORY_FALLBACK = True


def is_db_connected():
    """
    Checks if the database is online (or running in fallback mode).
    """
    if USE_IN_MEMORY_FALLBACK:
        return True
    if db is None:
        return False
    try:
        client.admin.command('ping')
        return True
    except Exception:
        return False


def init_db():
    """
    Initializes collections, indexes, and seeds orders if using MongoDB.
    """
    if USE_IN_MEMORY_FALLBACK:
        print("[MOCK DB] In-memory database initialized with mock orders.")
        return True

    if db is None:
        return False

    try:
        # Setup collections indexes
        db.users.create_index("email", unique=True)
        db.users.create_index("created_at")
        db.orders.create_index("order_id", unique=True)
        db.complaints.create_index("user_id")
        db.complaints.create_index("created_at")
        db.escalations.create_index("user_id")
        db.escalations.create_index("created_at")
        db.chats.create_index("user_id")

        # Seed mock orders if empty
        if db.orders.count_documents({}) == 0:
            mock_orders_list = [
                {"order_id": "ORD12345", "status": "In Transit", "customer_name": "John Doe"},
                {"order_id": "ORD23456", "status": "Processing", "customer_name": "Jane Smith"},
                {"order_id": "ORD34567", "status": "Delivered", "customer_name": "Robert Johnson"},
                {"order_id": "ORD55555", "status": "Shipped", "customer_name": "Alice Brown"},
            ]
            db.orders.insert_many(mock_orders_list)
            print("Database: Seeded database with mock orders.")
        
        return True
    except Exception as e:
        print(f"Error initializing database: {e}")
        return False


def register_user(name, email, phone, location):
    """
    Registers a new user or retrieves the existing user's ID.
    """
    name = str(name).strip()
    email = str(email).strip().lower()
    phone = str(phone).strip()
    location = str(location).strip()

    if USE_IN_MEMORY_FALLBACK:
        # Check if user already exists in mock DB
        for uid, user in MOCK_USERS.items():
            if user["email"] == email:
                MOCK_USERS[uid].update({
                    "name": name,
                    "phone": phone,
                    "location": location,
                    "session_state.last_interaction": datetime.utcnow()
                })
                return uid

        # Create new user in mock DB
        uid = str(uuid.uuid4())
        MOCK_USERS[uid] = {
            "name": name,
            "email": email,
            "phone": phone,
            "location": location,
            "created_at": datetime.utcnow(),
            "session_state": {
                "waiting_for": None,
                "last_interaction": datetime.utcnow()
            }
        }
        print(f"[MOCK DB] Registered User: {name} ({email}) -> ID: {uid}")
        return uid

    if db is None:
        raise Exception("Database not connected")

    existing_user = db.users.find_one({"email": email})
    if existing_user:
        db.users.update_one(
            {"_id": existing_user["_id"]},
            {"$set": {
                "name": name,
                "phone": phone,
                "location": location,
                "session_state.last_interaction": datetime.utcnow()
            }}
        )
        return str(existing_user["_id"])

    user_doc = {
        "name": name,
        "email": email,
        "phone": phone,
        "location": location,
        "created_at": datetime.utcnow(),
        "session_state": {
            "waiting_for": None,
            "last_interaction": datetime.utcnow()
        }
    }
    
    result = db.users.insert_one(user_doc)
    return str(result.inserted_id)


def get_user(user_id):
    """
    Retrieves user by ID.
    """
    if USE_IN_MEMORY_FALLBACK:
        return MOCK_USERS.get(user_id)

    if db is None or not user_id:
        return None

    try:
        oid = ObjectId(user_id)
        return db.users.find_one({"_id": oid})
    except (InvalidId, TypeError):
        return None


def update_session_state(user_id, waiting_for):
    """
    Updates user session conversation state.
    """
    if USE_IN_MEMORY_FALLBACK:
        if user_id in MOCK_USERS:
            MOCK_USERS[user_id]["session_state"]["waiting_for"] = waiting_for
            MOCK_USERS[user_id]["session_state"]["last_interaction"] = datetime.utcnow()
            return True
        return False

    if db is None or not user_id:
        return False

    try:
        oid = ObjectId(user_id)
        db.users.update_one(
            {"_id": oid},
            {"$set": {
                "session_state.waiting_for": waiting_for,
                "session_state.last_interaction": datetime.utcnow()
            }}
        )
        return True
    except (InvalidId, TypeError):
        return False


def get_order_status(order_id):
    """
    Fetches the status of an order case-insensitively.
    """
    if not order_id:
        return None

    clean_id = order_id.strip().upper()

    if USE_IN_MEMORY_FALLBACK:
        return MOCK_ORDERS.get(clean_id)

    if db is None:
        return None

    order = db.orders.find_one({"order_id": {"$regex": f"^{clean_id}$", "$options": "i"}})
    return order


def save_complaint(user_id, message):
    """
    Saves a customer complaint.
    """
    if USE_IN_MEMORY_FALLBACK:
        complaint = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "message": message.strip(),
            "status": "Open",
            "created_at": datetime.utcnow()
        }
        MOCK_COMPLAINTS.append(complaint)
        print(f"[MOCK DB] Saved Complaint: {complaint}")
        return

    if db is None or not user_id:
        raise Exception("Database not connected or invalid user_id")

    complaint_doc = {
        "user_id": user_id,
        "message": message.strip(),
        "status": "Open",
        "created_at": datetime.utcnow()
    }
    db.complaints.insert_one(complaint_doc)


def save_escalation(user_id, message):
    """
    Saves an escalation request.
    """
    if USE_IN_MEMORY_FALLBACK:
        escalation = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "message": message.strip(),
            "created_at": datetime.utcnow()
        }
        MOCK_ESCALATIONS.append(escalation)
        print(f"[MOCK DB] Saved Escalation: {escalation}")
        return

    if db is None or not user_id:
        raise Exception("Database not connected or invalid user_id")

    escalation_doc = {
        "user_id": user_id,
        "message": message.strip(),
        "created_at": datetime.utcnow()
    }
    db.escalations.insert_one(escalation_doc)


def log_chat(user_id, sender, text):
    """
    Appends a new chat message to user's chat logs.
    """
    if USE_IN_MEMORY_FALLBACK:
        if user_id not in MOCK_CHATS:
            MOCK_CHATS[user_id] = []
        MOCK_CHATS[user_id].append({
            "sender": sender,
            "text": text.strip(),
            "timestamp": datetime.utcnow()
        })
        return True

    if db is None or not user_id:
        return False

    message_entry = {
        "sender": sender,
        "text": text.strip(),
        "timestamp": datetime.utcnow()
    }

    try:
        db.chats.update_one(
            {"user_id": user_id},
            {
                "$push": {"messages": message_entry},
                "$setOnInsert": {"created_at": datetime.utcnow()}
            },
            upsert=True
        )
        return True
    except Exception as e:
        print(f"Error logging chat message: {e}")
        return False
