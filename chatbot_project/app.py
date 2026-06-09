from flask import Flask, jsonify, render_template, request

from chatbot import SupportChatbot
from database import init_db


app = Flask(__name__)
init_db()
chatbot = SupportChatbot()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json(silent=True) or {}
        user_message = str(data.get("message", "")).strip()

        if not user_message:
            return jsonify({"response": "Please enter a message so I can help you."})

        bot_response = chatbot.get_response(user_message)
        return jsonify({"response": bot_response})
    except Exception:
        return jsonify(
            {
                "response": (
                    "Sorry, something went wrong while processing your message. "
                    "Please try again."
                )
            }
        )


@app.route("/complaint", methods=["POST"])
def complaint():
    try:
        data = request.get_json(silent=True) or {}
        user_message = str(data.get("message", "")).strip()

        if not user_message:
            return jsonify({"response": "Please provide complaint details."})

        chatbot.save_complaint(user_message)
        return jsonify(
            {
                "response": (
                    "Thank you for sharing the details. Your complaint has been "
                    "registered."
                )
            }
        )
    except Exception:
        return jsonify(
            {
                "response": (
                    "Sorry, I could not register your complaint right now. "
                    "Please try again."
                )
            }
        )


if __name__ == "__main__":
    app.run(debug=True)
