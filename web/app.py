# app.py
# Flask web server for the chatbot.
# Run: python web/app.py
# Then open http://localhost:5000

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, request, jsonify, session
from chatbot import ChatBot
from chatbot.brain.emotion_tracker import compute_scores

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.urandom(24)

_bots: dict = {}


def get_bot() -> ChatBot:
    sid = session.get("sid")
    if not sid or sid not in _bots:
        import uuid
        sid = str(uuid.uuid4())
        session["sid"] = sid
        _bots[sid] = ChatBot(name="Aria")
    return _bots[sid]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "empty message"}), 400

    bot = get_bot()
    response = bot.respond(user_message)

    history = bot.get_history()
    intent = history[-1]["intent"] if history else "unknown"
    emotion = history[-1]["emotion"] if history else None

    return jsonify({
        "response": response,
        "intent": intent,
        "emotion": emotion,
    })


@app.route("/api/history", methods=["GET"])
def history():
    bot = get_bot()
    return jsonify({"history": bot.get_history()})


@app.route("/api/clear", methods=["POST"])
def clear():
    bot = get_bot()
    msg = bot.clear_history()
    return jsonify({"message": msg})


@app.route("/api/dashboard", methods=["GET"])
def dashboard_data():
    bot = get_bot()
    data = compute_scores(bot.get_history())
    data["user_name"] = bot.user_name
    return jsonify(data)


if __name__ == "__main__":
    print("-------------------------------------------")
    print("  Aria chatbot  ->  http://localhost:5000")
    print("  Dashboard     ->  http://localhost:5000/dashboard")
    print("  Ctrl+C to stop")
    print("-------------------------------------------")
    app.run(debug=False, host="0.0.0.0", port=5000)
