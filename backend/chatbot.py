import re
import os
import sys

# Ensure the backend directory is in the import path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import (
    get_user,
    update_session_state,
    get_order_status,
    save_complaint,
    save_escalation,
)


class SupportChatbot:
    def __init__(self):
        pass

    def get_response(self, user_id, user_message):
        """
        Processes the message for a specific user statefully, updates their state,
        and returns the bot's response text.
        """
        message = str(user_message).strip()
        if not message:
            return "Please enter a message so I can help you."

        normalized = message.lower()

        # 1. Fetch user information and session state from database
        user = get_user(user_id)
        if not user:
            return "Session error. Please register or re-onboard to begin chatting."

        user_name = user.get("name", "Customer")
        session_state = user.get("session_state", {})
        waiting_for = session_state.get("waiting_for")

        # 2. Check Stateful Flows First
        # Stateful flow: Waiting for Order ID
        if waiting_for == "order_id":
            # Allow user to cancel the stateful action
            if normalized in ["cancel", "quit", "exit"]:
                update_session_state(user_id, None)
                return "Order tracking cancelled. What else can I help you with?"

            order_id = self.extract_order_id(message)
            if order_id:
                # Valid order ID extracted
                update_session_state(user_id, None)  # Reset state
                order = get_order_status(order_id)
                if order:
                    return f"Thank you, {user_name}. Your order {order['order_id']} is currently: **{order['status']}**."
                else:
                    return (
                        f"I couldn't find an order with ID **{order_id}**. "
                        "Please check the order number and try again, or type 'cancel' to exit."
                    )
            return "Please share a valid Order ID (e.g., ORD12345), or type 'cancel' to stop tracking."

        # Stateful flow: Waiting for Complaint Details
        if waiting_for == "complaint_details":
            if normalized in ["cancel", "quit", "exit"]:
                update_session_state(user_id, None)
                return "Complaint registration cancelled. What else can I help you with?"

            save_complaint(user_id, message)
            update_session_state(user_id, None)  # Reset state
            return (
                "Thank you for sharing the details. Your complaint has been successfully "
                "registered. A customer support manager will review it and get back to you shortly."
            )

        # 3. Check Human Escalation
        if self.is_escalation(normalized):
            save_escalation(user_id, message)
            update_session_state(user_id, None)
            return "Connecting you to a human agent... Please hold on. (Your request has been logged)."

        # 4. Check Greetings
        if self.is_greeting(normalized):
            return f"Hello {user_name}! How can I help you today? You can ask me about your orders, payment details, returns, or file a complaint."

        # 5. Check Order Tracking Trigger
        if self.is_order_query(normalized):
            order_id = self.extract_order_id(message)
            if order_id:
                order = get_order_status(order_id)
                if order:
                    return f"Your order {order['order_id']} is currently: **{order['status']}**."
                else:
                    return f"I found the order ID **{order_id}**, but it does not exist in our database. Please double-check it."
            
            # Order ID is missing, enter stateful flow
            update_session_state(user_id, "order_id")
            return "Sure! Please provide your Order ID (for example: ORD12345) so I can check its status."

        # 6. Check Complaint Handling Trigger
        if self.is_complaint_query(normalized):
            # If they provided enough details in the message itself
            if len(message.split()) > 3:
                save_complaint(user_id, message)
                return (
                    "I am very sorry to hear that. I have registered your complaint, and our support "
                    "team will investigate this immediately. Thank you for reporting this."
                )
            else:
                update_session_state(user_id, "complaint_details")
                return "I'm sorry to hear you're having trouble. Please describe your complaint or the issue you faced in detail so I can register it."

        # 7. Check FAQs
        # FAQ: Return Policy
        if self.is_return_policy_query(normalized):
            return (
                "**Return Policy**: We allow returns within 7 days of delivery. "
                "The product must be in its original condition, unused, and with tags intact. "
                "Refunds are processed to the original payment method within 5-7 business days."
            )

        # FAQ: Support Timing
        if self.is_support_timing_query(normalized):
            return (
                "**Support Hours**: Our customer support team is available 24/7! "
                "You can reach out to us at any time, and we'll be happy to assist you."
            )

        # FAQ: Payment Security
        if self.is_payment_query(normalized):
            return (
                "**Payment Info**: All transactions on our platform are 100% secure. "
                "We use end-to-end industry-standard encryption and accept credit/debit cards, "
                "PayPal, Apple Pay, Google Pay, and major secure netbanking systems."
            )

        # 8. Unknown Query Handling (Polite clarification)
        return (
            "I'm sorry, I didn't quite catch that. Could you please rephrase? "
            "You can ask me to **track your order**, ask about our **return policy**, "
            "**payment options**, **support hours**, or type **'complaint'** to file an issue. "
            "If you need immediate help, type **'human'** or **'agent'** to escalate to a live agent."
        )

    @staticmethod
    def extract_order_id(message):
        """
        Extracts order IDs matching the pattern ORD followed by 5 or more digits.
        """
        match = re.search(r"\bORD\d{5,}\b", message, re.IGNORECASE)
        return match.group(0).upper() if match else None

    @staticmethod
    def is_greeting(message):
        greetings = ["hi", "hello", "hey", "greetings", "good morning", "good afternoon"]
        return any(word in message for word in greetings) or message.strip() in ["hi", "hello", "hey"]

    @staticmethod
    def is_order_query(message):
        return any(word in message for word in ["order", "track", "delivery", "parcel", "shipment", "package"])

    @staticmethod
    def is_payment_query(message):
        return any(word in message for word in ["payment", "pay", "charge", "refund", "price", "checkout"])

    @staticmethod
    def is_return_policy_query(message):
        return any(word in message for word in ["return", "returns", "exchange", "refund policy"])

    @staticmethod
    def is_support_timing_query(message):
        return any(word in message for word in ["support timing", "hours", "available", "24/7", "time", "open"])

    @staticmethod
    def is_complaint_query(message):
        return any(word in message for word in ["complaint", "issue", "problem", "broken", "damaged", "wrong", "delay", "poor"])

    @staticmethod
    def is_escalation(message):
        return any(word in message for word in ["human", "agent", "support executive", "representative", "person", "escalate"])
