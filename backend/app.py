import os
import re
import sys
from flask import Flask, request, jsonify, send_from_directory

# Ensure backend directory is in search path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import (
    init_db,
    register_user,
    get_order_status,
    save_complaint,
    save_escalation,
    log_chat,
    get_user,
    is_db_connected
)
from chatbot import SupportChatbot

# Resolve frontend directories relative to backend
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(
    __name__,
    static_folder=FRONTEND_DIR,
    static_url_path=""
)

# Initialize chatbot engine
chatbot = SupportChatbot()

# Initialize Database on startup
db_initialized = init_db()
if not db_initialized:
    print("Warning: Database initialization failed. Ensure MongoDB is running.")


# Block API calls if the database connection is offline
@app.before_request
def check_db_health():
    # Check if the request is targeting backend API endpoints
    if request.path.startswith(("/register-user", "/chat", "/orders/", "/complaint", "/escalate")):
        if not is_db_connected():
            return jsonify({
                "success": False,
                "error": "Database connection is offline. Please configure a valid MONGODB_URI in your .env file."
            }), 503


# Native CORS handler for local development flexibility
@app.after_request
def add_cors_headers(response):
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
    response.headers.add("Access-Control-Allow-Methods", "GET,PUT,POST,DELETE,OPTIONS")
    return response


# Email validation helper
def is_valid_email(email):
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return re.match(pattern, email) is not None


# Phone validation helper (accepts digits, dashes, spaces, and plus signs)
def is_valid_phone(phone):
    pattern = r"^\+?[0-9\s\-]{7,15}$"
    return re.match(pattern, phone) is not None


@app.route("/", methods=["GET"])
def index():
    """Serves the frontend application."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/register-user", methods=["POST"])
def register():
    """
    Onboards a user. Collects Name, Email, Phone, and Location.
    Saves user in MongoDB "users" collection.
    """
    try:
        data = request.get_json(silent=True) or {}
        
        name = str(data.get("name", "")).strip()
        email = str(data.get("email", "")).strip()
        phone = str(data.get("phone", "")).strip()
        location = str(data.get("location", "")).strip()

        # Validate inputs
        errors = []
        if not name:
            errors.append("Full Name is required.")
        if not email or not is_valid_email(email):
            errors.append("A valid Email Address is required.")
        if not phone or not is_valid_phone(phone):
            errors.append("A valid Phone Number (7-15 digits) is required.")
        if not location:
            errors.append("Location is required.")

        if errors:
            return jsonify({"success": False, "errors": errors}), 400

        user_id = register_user(name, email, phone, location)
        return jsonify({
            "success": True,
            "user_id": user_id,
            "name": name,
            "message": "User registered successfully."
        })

    except Exception as e:
        app.logger.error(f"Error in /register-user: {e}")
        return jsonify({"success": False, "error": "Internal Server Error"}), 500


@app.route("/chat", methods=["POST"])
def chat():
    """
    Accepts user_id and message.
    Processes NLP chatbot logic and returns bot response.
    Logs messages statefully to MongoDB.
    """
    try:
        data = request.get_json(silent=True) or {}
        user_id = str(data.get("user_id", "")).strip()
        message = str(data.get("message", "")).strip()

        # Security validation
        if not user_id:
            return jsonify({"success": False, "error": "Unauthorized: user_id is missing."}), 401
        if not message:
            return jsonify({"success": False, "error": "Message content cannot be empty."}), 400

        # Validate user exists in DB
        user = get_user(user_id)
        if not user:
            return jsonify({"success": False, "error": "User session expired or user not found."}), 404

        # Log user's chat message to DB
        log_chat(user_id, "user", message)

        # Get bot response (which will handle state machine)
        bot_response = chatbot.get_response(user_id, message)

        # Log bot's chat message to DB
        log_chat(user_id, "bot", bot_response)

        return jsonify({
            "success": True,
            "response": bot_response
        })

    except Exception as e:
        app.logger.error(f"Error in /chat: {e}")
        return jsonify({
            "success": False,
            "error": "Sorry, I encountered an error. Please try again."
        }), 500


@app.route("/orders/<order_id>", methods=["GET"])
def track_order(order_id):
    """
    Directly fetches order status for API clients.
    """
    try:
        order = get_order_status(order_id)
        if not order:
            return jsonify({"success": False, "error": "Order not found."}), 404

        return jsonify({
            "success": True,
            "order_id": order["order_id"],
            "status": order["status"],
            "customer_name": order["customer_name"]
        })

    except Exception as e:
        app.logger.error(f"Error in GET /orders/{order_id}: {e}")
        return jsonify({"success": False, "error": "Internal Server Error"}), 500


@app.route("/complaint", methods=["POST"])
def register_complaint():
    """
    Direct endpoint for logging complaints.
    """
    try:
        data = request.get_json(silent=True) or {}
        user_id = str(data.get("user_id", "")).strip()
        message = str(data.get("message", "")).strip()

        if not user_id:
            return jsonify({"success": False, "error": "user_id is required"}), 400
        if not message:
            return jsonify({"success": False, "error": "Complaint details are required"}), 400

        user = get_user(user_id)
        if not user:
            return jsonify({"success": False, "error": "User not found."}), 404

        save_complaint(user_id, message)
        return jsonify({
            "success": True,
            "message": "Complaint successfully registered."
        })

    except Exception as e:
        app.logger.error(f"Error in /complaint: {e}")
        return jsonify({"success": False, "error": "Internal Server Error"}), 500


@app.route("/escalate", methods=["POST"])
def escalate_to_agent():
    """
    Direct endpoint for agent escalation.
    """
    try:
        data = request.get_json(silent=True) or {}
        user_id = str(data.get("user_id", "")).strip()
        message = str(data.get("message", "")).strip()

        if not user_id:
            return jsonify({"success": False, "error": "user_id is required"}), 400

        user = get_user(user_id)
        if not user:
            return jsonify({"success": False, "error": "User not found."}), 404

        save_escalation(user_id, message or "Requested human agent support")
        return jsonify({
            "success": True,
            "message": "Escalation logged successfully."
        })

    except Exception as e:
        app.logger.error(f"Error in /escalate: {e}")
        return jsonify({"success": False, "error": "Internal Server Error"}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
