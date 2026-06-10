# 🤖 AI Customer Support Chatbot

A **production-ready, full-stack AI Customer Support Chatbot** built with Flask, MongoDB Atlas, and a premium WhatsApp-inspired web interface. Features stateful NLP conversation management, user onboarding, order tracking, complaint registration, and human agent escalation.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🧠 Stateful NLP | Multi-turn conversations with session memory per user |
| 📦 Order Tracking | Extract Order IDs from natural language messages |
| 📝 Complaint Registration | Two-step stateful complaint logging |
| 👤 Human Escalation | Route user to live agent with one message |
| 💬 FAQ Engine | Returns policy, payment security, support hours |
| 🗄️ MongoDB Atlas | Cloud database with auto-indexing and seeding |
| 🔄 Fallback Mode | In-memory database when MongoDB is offline |
| 🎨 Premium UI | WhatsApp-inspired glassmorphism dark/light chat interface |
| 🔒 XSS Protection | All user inputs sanitized before DOM rendering |
| 🚀 Cloud Ready | Render / Railway / Heroku compatible with one-click config |

---

## 🗂️ Project Structure

```
ChatBot/
├── backend/
│   ├── __init__.py        # Package initializer
│   ├── app.py             # Flask API server & route definitions
│   ├── chatbot.py         # Stateful NLP engine & intent classifier
│   └── database.py        # MongoDB Atlas driver + in-memory fallback
├── frontend/
│   ├── index.html         # Onboarding modal + chat dashboard layout
│   ├── style.css          # Premium WhatsApp-style responsive CSS
│   └── script.js          # Chat client logic, API calls, XSS sanitizer
├── .env                   # Local environment variables (DO NOT COMMIT)
├── .env.example           # Template for environment variables
├── requirements.txt       # Python dependencies
├── Procfile               # Process file for Render/Heroku
├── render.yaml            # Infrastructure-as-Code for Render deployment
└── README.md              # This file
```

---

## 🚀 Quick Start (Local Development)

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd ChatBot
```

### 2. Create a virtual environment and install dependencies
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

### 3. Configure environment variables
```bash
cp .env.example .env
```

Edit `.env` and paste your **MongoDB Atlas URI**:
```env
MONGODB_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/support_chatbot?retryWrites=true&w=majority
PORT=5001
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
```

> **No MongoDB?** The app automatically switches to an **in-memory fallback database** with pre-seeded mock orders so you can test everything immediately.

### 4. Run the server
```bash
python backend/app.py
```

### 5. Open the app
Navigate to `http://localhost:5001` in your browser.

---

## 🧪 Sample Test Conversations

Once the app is running, try these flows:

| Scenario | What to type |
|---|---|
| Greeting | `"Hello"` or `"Hi"` |
| Order Tracking | `"Where is my order?"` → then `"ORD12345"` |
| Return Policy | `"What is your return policy?"` |
| Payment Info | `"Is my payment secure?"` |
| Support Hours | `"What are your support hours?"` |
| File Complaint | `"complaint"` → describe the issue |
| Talk to Agent | `"human"` or `"Connect me to an agent"` |

### 📦 Pre-seeded Mock Orders
| Order ID | Status | Customer |
|---|---|---|
| ORD12345 | In Transit | John Doe |
| ORD23456 | Processing | Jane Smith |
| ORD34567 | Delivered | Robert Johnson |
| ORD55555 | Shipped | Alice Brown |

---

## 📡 REST API Reference

### `POST /register-user`
Register a new user before chatting.

**Request body:**
```json
{
  "name": "Saumya Singh",
  "email": "saumya@example.com",
  "phone": "9876543210",
  "location": "Mumbai, India"
}
```

**Response:**
```json
{
  "success": true,
  "user_id": "abc123-...",
  "name": "Saumya Singh",
  "message": "User registered successfully."
}
```

---

### `POST /chat`
Send a message and receive a stateful bot response.

**Request body:**
```json
{
  "user_id": "abc123-...",
  "message": "Where is my order?"
}
```

**Response:**
```json
{
  "success": true,
  "response": "Sure! Please provide your Order ID (for example: ORD12345) so I can check its status."
}
```

---

### `GET /orders/<order_id>`
Directly fetch order status.

```bash
GET /orders/ORD12345
```

**Response:**
```json
{
  "success": true,
  "order_id": "ORD12345",
  "status": "In Transit",
  "customer_name": "John Doe"
}
```

---

### `POST /complaint`
Directly register a complaint.

**Request body:**
```json
{
  "user_id": "abc123-...",
  "message": "My package arrived damaged."
}
```

---

### `POST /escalate`
Request a human agent.

**Request body:**
```json
{
  "user_id": "abc123-...",
  "message": "Please connect me to a live agent."
}
```

---

## 🗄️ MongoDB Collections Schema

### `users`
```json
{
  "_id": "ObjectId",
  "name": "Saumya Singh",
  "email": "saumya@example.com",
  "phone": "9876543210",
  "location": "Mumbai, India",
  "created_at": "datetime",
  "session_state": {
    "waiting_for": null,
    "last_interaction": "datetime"
  }
}
```

### `orders`
```json
{ "order_id": "ORD12345", "status": "In Transit", "customer_name": "John Doe" }
```

### `complaints`
```json
{ "user_id": "string", "message": "string", "status": "Open", "created_at": "datetime" }
```

### `escalations`
```json
{ "user_id": "string", "message": "string", "created_at": "datetime" }
```

### `chats`
```json
{
  "user_id": "string",
  "messages": [
    { "sender": "user", "text": "Hello", "timestamp": "datetime" },
    { "sender": "bot",  "text": "Hello Saumya!", "timestamp": "datetime" }
  ]
}
```

---

## ☁️ Cloud Deployment (Render)

1. Push the project to a **GitHub repository**.
2. Go to [render.com](https://render.com) → **New Web Service** → connect your repo.
3. Render auto-detects `render.yaml` and configures the service.
4. Add environment variable in the Render dashboard:
   - `MONGODB_URI` → your Atlas connection string
5. Click **Deploy** — your chatbot will be live in ~2 minutes! 🎉

---

## 🛡️ Security Notes

- Never commit `.env` to version control — add it to `.gitignore`.
- The `SECRET_KEY` should be a long random string in production.
- MongoDB Atlas: restrict IP access to your Render server's IP only in the Atlas Network Access settings.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, Flask 3.0 |
| Database | MongoDB Atlas (pymongo 4.6) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Fonts | Google Fonts — Inter |
| WSGI Server | Gunicorn 21.2 |
| Deployment | Render (render.yaml + Procfile) |
