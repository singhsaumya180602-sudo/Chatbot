import re

from database import (
    get_order_status,
    insert_complaint,
    insert_escalation,
)


STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "be",
    "by",
    "can",
    "do",
    "does",
    "explain",
    "for",
    "from",
    "give",
    "how",
    "in",
    "is",
    "me",
    "of",
    "on",
    "please",
    "tell",
    "the",
    "this",
    "to",
    "what",
    "when",
    "where",
    "which",
    "why",
    "with",
    "you",
}


PROJECT_KNOWLEDGE = [
    {
        "title": "Project Overview",
        "keywords": ["project", "introduction", "overview", "what is chatbot", "chatbot project"],
        "answer": (
            "This project is an AI-powered customer support chatbot that handles "
            "routine customer queries, gives instant FAQ responses, tracks orders, "
            "stores complaints, and escalates complex issues to a human agent."
        ),
    },
    {
        "title": "Project Background",
        "keywords": ["background", "modern business", "traditional customer support", "why chatbot"],
        "answer": (
            "The project background is based on the need for faster customer support. "
            "Manual support can be slow, costly, and limited, while chatbots can "
            "answer users in real time and reduce support workload."
        ),
    },
    {
        "title": "Project Objective",
        "keywords": ["project objective", "objectives", "objective", "aim", "goal", "purpose"],
        "answer": (
            "The main objective is to automate customer support, provide 24/7 "
            "assistance, reduce support workload, improve response time, and "
            "transfer complex issues to human agents when needed."
        ),
    },
    {
        "title": "Problem Statement",
        "keywords": ["problem", "problem statement", "challenge", "traditional support"],
        "answer": (
            "Traditional support often has delayed responses, high dependency on "
            "human agents, limited availability, high cost, and difficulty handling "
            "large query volumes. The chatbot solves this with fast automated support."
        ),
    },
    {
        "title": "Project Scope",
        "keywords": ["project scope", "scope of the project", "scope", "included", "functions", "functionality"],
        "answer": (
            "The project scope includes conversation flow design, NLP-based intent "
            "handling, FAQ automation, order status support, complaint handling, "
            "human-agent transfer, chat records, and website or mobile integration."
        ),
    },
    {
        "title": "Out Of Scope",
        "keywords": ["out of scope", "not include", "limitation", "limits", "complete human replacement"],
        "answer": (
            "The project does not include advanced emotional intelligence or complete "
            "human replacement. Complex customer issues still require human support."
        ),
    },
    {
        "title": "Architecture",
        "keywords": ["architecture", "components", "system design", "structure"],
        "answer": (
            "The chatbot architecture includes a user interface, NLP engine, "
            "database management system, AI/learning module concept, and human "
            "agent support system."
        ),
    },
    {
        "title": "User Interface",
        "keywords": ["ui", "interface", "frontend", "chat window", "design"],
        "answer": (
            "The chatbot UI should be simple, responsive, and user-friendly with a "
            "chat window, send button, typing indicator, quick replies, and smooth "
            "desktop and mobile support."
        ),
    },
    {
        "title": "NLP Engine",
        "keywords": ["nlp", "natural language", "intent", "understand"],
        "answer": (
            "The NLP engine reads the customer message, identifies the intent, and "
            "chooses the correct action, such as asking for an order ID or returning "
            "an FAQ answer."
        ),
    },
    {
        "title": "AI Module",
        "keywords": ["ai module", "machine learning", "learning module", "improve responses", "accuracy"],
        "answer": (
            "The AI and machine learning module is planned to help the chatbot learn "
            "from customer interactions and improve response accuracy over time."
        ),
    },
    {
        "title": "Database",
        "keywords": ["database", "data", "store", "records", "chat history"],
        "answer": (
            "The database stores useful support data such as order details, FAQs, "
            "complaints, escalations, chat records, customer data, and product "
            "information when required."
        ),
    },
    {
        "title": "Human Agent Support",
        "keywords": ["human agent support", "support agent", "support executive", "transfer", "escalation"],
        "answer": (
            "If the chatbot cannot solve an issue, it transfers the query to a human "
            "support agent for further assistance."
        ),
    },
    {
        "title": "Conversation Flow",
        "keywords": ["conversation", "flow", "conversation flow", "steps"],
        "answer": (
            "The conversation flow is simple: the customer enters a query, the bot "
            "detects intent, checks the database or FAQ rules, sends a relevant "
            "reply, and escalates to a human agent if the issue is not solved."
        ),
    },
    {
        "title": "Conversation Example",
        "keywords": ["example conversation", "order example", "sample conversation", "where is my order"],
        "answer": (
            "Example flow: the customer asks 'Where is my order?', the bot asks for "
            "the order ID, the customer enters ORD12345, and the bot returns the "
            "current order status."
        ),
    },
    {
        "title": "Response Types",
        "keywords": ["response types", "responses", "informational", "transactional"],
        "answer": (
            "The chatbot supports informational responses, transactional responses, "
            "FAQ responses, and escalation responses."
        ),
    },
    {
        "title": "Chatbot Features",
        "keywords": ["chatbot features", "features of chatbot", "feature", "features", "benefits"],
        "answer": (
            "Key features include 24/7 support, instant replies, multi-user handling, "
            "FAQ automation, secure interaction, personalized communication, and "
            "human agent support."
        ),
    },
    {
        "title": "Stakeholders",
        "keywords": ["stakeholder", "stakeholders", "team", "department"],
        "answer": (
            "Main stakeholders include the customer support department, AI "
            "development team, IT infrastructure team, project manager, and end "
            "users or customers."
        ),
    },
    {
        "title": "Customer Support Department",
        "keywords": ["customer support department", "support team", "support requirements"],
        "answer": (
            "The customer support department provides common customer queries, "
            "interaction patterns, and feedback to improve chatbot responses."
        ),
    },
    {
        "title": "AI Development Team",
        "keywords": ["ai development team", "developers", "development team", "coding"],
        "answer": (
            "The AI development team designs and builds the chatbot, including "
            "coding, NLP logic, AI integration planning, and optimization."
        ),
    },
    {
        "title": "IT Infrastructure Team",
        "keywords": ["it infrastructure", "server", "cloud", "deployment", "maintenance"],
        "answer": (
            "The IT infrastructure team manages server setup, hosting, deployment, "
            "technical support, and system maintenance."
        ),
    },
    {
        "title": "Project Manager",
        "keywords": ["project manager", "manager", "timeline", "coordination"],
        "answer": (
            "The project manager monitors progress, manages timelines, coordinates "
            "teams, and helps ensure successful project completion."
        ),
    },
    {
        "title": "End Users",
        "keywords": ["end users", "customers", "users", "feedback"],
        "answer": (
            "End users are the customers who interact with the chatbot. Their "
            "feedback helps evaluate and improve chatbot performance."
        ),
    },
    {
        "title": "Requirement Analysis",
        "keywords": ["requirement analysis", "requirements", "analysis"],
        "answer": (
            "Requirement analysis identifies the chatbot's functions, technical "
            "needs, resources, and quality expectations before development starts."
        ),
    },
    {
        "title": "Functional Requirements",
        "keywords": ["functional requirement", "functional requirements", "main features and operations"],
        "answer": (
            "Functional requirements include understanding customer queries, "
            "providing automated responses, handling many users, redirecting complex "
            "issues, storing conversation history, and supporting web or mobile use."
        ),
    },
    {
        "title": "Non-Functional Requirements",
        "keywords": [
            "non functional requirements",
            "non-functional requirements",
            "non functional",
            "non-functional",
            "performance",
            "quality",
        ],
        "answer": (
            "Non-functional requirements include fast response time, security and "
            "privacy, 24/7 availability, reliable performance, a user-friendly "
            "interface, and high-traffic handling."
        ),
    },
    {
        "title": "Feasibility",
        "keywords": ["feasibility", "feasibility study"],
        "answer": (
            "The project is feasible because chatbot technologies are available, it "
            "can reduce support costs, it can integrate with existing systems, and "
            "it can be completed with proper planning."
        ),
    },
    {
        "title": "Technical Feasibility",
        "keywords": ["technical feasibility", "technically feasible"],
        "answer": (
            "The project is technically feasible because AI, NLP, database, cloud, "
            "and chatbot development technologies are easily available."
        ),
    },
    {
        "title": "Economic Feasibility",
        "keywords": ["economic feasibility", "cost", "operational cost", "economically"],
        "answer": (
            "The project is economically feasible because chatbot automation can "
            "reduce manual support effort and lower operational costs."
        ),
    },
    {
        "title": "Operational Feasibility",
        "keywords": ["operational feasibility", "existing system", "operations"],
        "answer": (
            "The project is operationally feasible because the chatbot can integrate "
            "with existing support systems and improve service efficiency."
        ),
    },
    {
        "title": "Schedule Feasibility",
        "keywords": ["schedule feasibility", "planned timeline", "complete within timeline"],
        "answer": (
            "The project is schedule-feasible when requirement analysis, design, "
            "development, testing, deployment, and monitoring are planned properly."
        ),
    },
    {
        "title": "Resources",
        "keywords": ["resources", "resource requirements"],
        "answer": (
            "Resources include computer systems, internet connectivity, hosting, "
            "Python, NLP tools, a database system, chatbot development tools, "
            "developers, testers, managers, and support experts."
        ),
    },
    {
        "title": "Hardware Requirements",
        "keywords": ["hardware", "computer systems", "internet connectivity", "hosting platform"],
        "answer": (
            "Hardware requirements include computer systems, internet connectivity, "
            "and a server or hosting platform."
        ),
    },
    {
        "title": "Software Requirements",
        "keywords": ["software requirements", "python programming", "nlp libraries", "database management"],
        "answer": (
            "Software requirements include Python, NLP tools or libraries, a database "
            "management system, and a chatbot development platform."
        ),
    },
    {
        "title": "Human Resources",
        "keywords": ["human resources", "testing team", "software engineers", "support experts"],
        "answer": (
            "Human resources include a project manager, AI developers, software "
            "engineers, a testing team, and customer support experts."
        ),
    },
    {
        "title": "Tools And Technologies",
        "keywords": ["tools", "technologies", "technology stack"],
        "answer": (
            "The project uses Python for backend programming, NLP for language "
            "understanding, a database for storage, HTML/CSS/JavaScript for the "
            "frontend, and hosting or cloud services for deployment."
        ),
    },
    {
        "title": "Project Timeline",
        "keywords": ["timeline", "schedule", "planning", "weeks"],
        "answer": (
            "The planned schedule is requirement analysis in weeks 1-2, design and "
            "development in weeks 3-6, testing and refinement in weeks 7-9, and "
            "deployment and monitoring in weeks 10-11."
        ),
    },
    {
        "title": "Risk Assessment",
        "keywords": ["risk", "risks", "risk assessment"],
        "answer": (
            "Main risks include technical integration failures, incorrect chatbot "
            "responses, privacy concerns, development delays, user dissatisfaction, "
            "and server downtime."
        ),
    },
    {
        "title": "Communication Plan",
        "keywords": ["communication", "communication plan", "meetings", "reports"],
        "answer": (
            "The communication plan includes regular meetings, progress reports, "
            "technical documentation, stakeholder feedback, and task monitoring."
        ),
    },
    {
        "title": "Expected Outcomes",
        "keywords": ["expected outcomes", "expected outcome", "outcomes", "result", "advantages"],
        "answer": (
            "Expected outcomes include faster query resolution, improved customer "
            "satisfaction, 24/7 availability, reduced operating cost, better "
            "engagement, and lower workload for support staff."
        ),
    },
    {
        "title": "Security",
        "keywords": ["security", "privacy", "secure"],
        "answer": (
            "The system should protect customer data and chat records, keep "
            "interactions secure, and follow privacy-focused handling of support "
            "information."
        ),
    },
    {
        "title": "Design Considerations",
        "keywords": ["design considerations", "simplicity", "accuracy", "speed", "scalability"],
        "answer": (
            "Important design considerations are simplicity, accuracy, speed, "
            "scalability, and security."
        ),
    },
    {
        "title": "Design Challenges",
        "keywords": ["design challenges", "complex queries", "incorrect responses", "customer dissatisfaction"],
        "answer": (
            "Design challenges include understanding complex queries, maintaining a "
            "natural conversation flow, handling multiple requests, avoiding wrong "
            "answers, and managing dissatisfied users."
        ),
    },
    {
        "title": "Design Outcomes",
        "keywords": ["design outcomes", "structured architecture", "smooth conversation", "manual workload"],
        "answer": (
            "The design phase should produce structured architecture, smooth "
            "conversation flow, better user interaction, faster communication, "
            "efficient support handling, and reduced manual workload."
        ),
    },
    {
        "title": "Conclusion",
        "keywords": ["conclusion", "summary", "final result"],
        "answer": (
            "In conclusion, the chatbot project aims to deliver automated, reliable, "
            "and user-friendly customer support that improves satisfaction and "
            "reduces operational workload."
        ),
    },
]


class SupportChatbot:
    def __init__(self):
        self.waiting_for_order_id = False
        self.waiting_for_complaint_details = False
        self.user_name = None

    def get_response(self, user_message):
        message = user_message.strip()
        normalized = message.lower()

        if not message:
            return "Please enter a message so I can help you."

        if self.waiting_for_order_id:
            order_id = self.extract_order_id(message)
            if order_id:
                self.waiting_for_order_id = False
                return self.respond_with_order_status(order_id)
            return "Please share a valid order ID, for example ORD12345."

        if self.waiting_for_complaint_details:
            self.waiting_for_complaint_details = False
            return self.save_complaint(message)

        if self.is_thanks(normalized):
            return "You're welcome. Is there anything else I can help you with?"

        if self.is_goodbye(normalized):
            return "Thank you for contacting support. Have a great day."

        if self.is_bot_identity_query(normalized):
            return (
                "I am an AI customer support chatbot. I can answer project "
                "questions, track orders, handle complaints, and escalate to a "
                "human agent."
            )

        if self.is_wellbeing_query(normalized):
            return "I'm doing well and ready to help you."

        if self.is_greeting(normalized):
            if self.user_name:
                return f"Hello {self.user_name}! How can I help you today?"
            return "Hello! How can I help you today?"

        name = self.extract_name(message)
        if name:
            self.user_name = name
            return f"Nice to meet you, {name}. How can I help you today?"

        if self.is_escalation_request(normalized):
            insert_escalation(message)
            return (
                "Your query has been escalated to a human support agent. "
                "Please wait..."
            )

        knowledge_answer = self.find_project_answer(normalized)
        if knowledge_answer:
            return knowledge_answer

        if self.is_order_query(normalized):
            order_id = self.extract_order_id(message)
            if order_id:
                return self.respond_with_order_status(order_id)
            self.waiting_for_order_id = True
            return "Sure, please share your order ID, for example ORD12345."

        if self.is_payment_query(normalized):
            return "Payments are secure and instantly processed."

        if self.is_return_policy_query(normalized):
            return "Returns allowed within 7 days."

        if self.is_support_timing_query(normalized):
            return "We are available 24/7."

        if self.is_complaint_query(normalized):
            if self.has_complaint_details(normalized):
                return self.save_complaint(message)
            self.waiting_for_complaint_details = True
            return "I'm sorry to hear that. Please describe the issue briefly."

        if self.is_faq_query(normalized):
            return (
                "I can help with orders, payments, returns, support timings, "
                "complaints, human agent requests, and project questions such as "
                "objectives, scope, architecture, NLP, database, risks, and timeline."
            )

        if self.is_short_unclear_message(normalized):
            return (
                "Please ask me about orders, payment, returns, complaints, human "
                "support, or the chatbot project details."
            )

        return "Sorry, I didn't understand. Can you rephrase?"

    def respond_with_order_status(self, order_id):
        status = get_order_status(order_id)
        if status:
            return f"Your order {order_id.upper()} is currently {status}."
        return (
            f"I couldn't find order {order_id.upper()}. "
            "Please check the order ID and try again."
        )

    def save_complaint(self, user_message):
        insert_complaint(user_message)
        return (
            "Thank you for sharing the details. Your complaint has been "
            "registered."
        )

    @staticmethod
    def extract_order_id(message):
        match = re.search(r"\bORD\d{5,}\b", message, re.IGNORECASE)
        return match.group(0).upper() if match else None

    @staticmethod
    def extract_name(message):
        match = re.search(
            r"\b(?:my name is|i am|i'm)\s+([a-zA-Z][a-zA-Z ]{1,30})\b",
            message,
            re.IGNORECASE,
        )
        if not match:
            return None

        name = " ".join(match.group(1).strip().split())
        stop_words = ["asking", "looking", "trying"]
        if name.lower() in stop_words:
            return None
        return name.title()

    @staticmethod
    def is_greeting(message):
        return any(word in message.split() for word in ["hi", "hello", "hey"])

    @staticmethod
    def is_thanks(message):
        return any(word in message for word in ["thank", "thanks", "thank you"])

    @staticmethod
    def is_goodbye(message):
        return any(word in message.split() for word in ["bye", "goodbye", "exit"])

    @staticmethod
    def is_bot_identity_query(message):
        identity_phrases = [
            "who are you",
            "what are you",
            "your name",
            "about yourself",
            "what can you do",
        ]
        return any(phrase in message for phrase in identity_phrases)

    @staticmethod
    def is_wellbeing_query(message):
        return any(phrase in message for phrase in ["how are you", "how r u"])

    @staticmethod
    def is_order_query(message):
        return "order" in message or "order id" in message or "track" in message

    @staticmethod
    def is_payment_query(message):
        return "payment" in message or "paid" in message or "transaction" in message

    @staticmethod
    def is_return_policy_query(message):
        return "return" in message or "refund" in message or "exchange" in message

    @staticmethod
    def is_support_timing_query(message):
        timing_words = [
            "support timing",
            "support time",
            "support hours",
            "available",
            "availability",
            "24/7",
            "hours",
        ]
        return any(word in message for word in timing_words)

    @staticmethod
    def is_complaint_query(message):
        project_phrases = [
            "problem statement",
            "design challenge",
            "design challenges",
            "project challenge",
            "project challenges",
        ]
        if any(phrase in message for phrase in project_phrases):
            return False

        complaint_words = [
            "complaint",
            "issue",
            "problem",
            "not working",
            "broken",
            "damaged",
            "wrong",
            "late",
            "delay",
        ]
        return any(word in message for word in complaint_words)

    @staticmethod
    def has_complaint_details(message):
        return len(message.split()) > 3

    @staticmethod
    def is_escalation_request(message):
        project_phrases = [
            "human resource",
            "human resources",
            "human agent support",
            "support system",
        ]
        if any(phrase in message for phrase in project_phrases):
            return False

        escalation_words = ["human", "agent", "support executive"]
        return any(word in message for word in escalation_words)

    @staticmethod
    def is_faq_query(message):
        return any(word in message for word in ["faq", "question", "help", "what can you do"])

    @staticmethod
    def is_short_unclear_message(message):
        return len(message.split()) <= 2

    @staticmethod
    def find_project_answer(message):
        if "non functional" in message or "non-functional" in message:
            return next(
                item["answer"]
                for item in PROJECT_KNOWLEDGE
                if item["title"] == "Non-Functional Requirements"
            )

        if "human resources" in message or "human resource" in message:
            return next(
                item["answer"]
                for item in PROJECT_KNOWLEDGE
                if item["title"] == "Human Resources"
            )

        best_answer = None
        best_score = 0
        message_tokens = SupportChatbot.tokenize(message)

        for item in PROJECT_KNOWLEDGE:
            score = 0
            for keyword in item["keywords"]:
                if keyword in message:
                    score += len(keyword.split()) + 3

            searchable_text = " ".join([item["title"], *item["keywords"], item["answer"]])
            item_tokens = SupportChatbot.tokenize(searchable_text)
            common_tokens = message_tokens.intersection(item_tokens)
            score += len(common_tokens)

            if item["title"].lower() in message:
                score += 5

            if score > best_score:
                best_score = score
                best_answer = item["answer"]

        return best_answer if best_score >= 2 else None

    @staticmethod
    def tokenize(text):
        words = re.findall(r"[a-zA-Z0-9]+", text.lower())
        return {word for word in words if len(word) > 2 and word not in STOP_WORDS}


# Optional OpenAI integration placeholder:
# You can add an external AI provider here later if needed.
# The current project intentionally uses rule-based NLP and requires no paid API.
